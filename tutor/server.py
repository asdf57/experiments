#!/usr/bin/env python3
"""Socratic tutor web UI: each turn is a `claude -p --resume` call; state lives in SQLite.

  python3 server.py                          serve the UI
  python3 server.py register --title T       add/refresh the calling Claude Code session
  python3 server.py export-instructions --title T   print the vault note format
  python3 server.py adopt DIR --title T      move an existing experiment in as a session
  python3 server.py search TERM...           compact search over vault + workspaces
  python3 server.py index                    rebuild vault/INDEX.md
"""
import argparse
import base64
import json
import mimetypes
import os
import re
import sqlite3
import subprocess
import threading
import time
import uuid
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

APP = Path(__file__).resolve().parent
ROOT = APP.parent                      # ~/dev/experiments: default cwd for Claude
VAULT = ROOT / "vault"
SESSIONS = ROOT / "sessions"            # one workspace dir per session
DB = APP / "tutor.db"
LIMITS = APP / "limits.json"            # latest rate_limit_event from any claude run
HOST = os.environ.get("TUTOR_HOST", "127.0.0.1")
PORT = int(os.environ.get("TUTOR_PORT", "8377"))
PERMISSION_MODE = os.environ.get("TUTOR_PERMISSION_MODE", "auto")
GIT_PUSH = os.environ.get("TUTOR_GIT_PUSH", "1") == "1"
AUTOSAVE_SECS = int(os.environ.get("TUTOR_AUTOSAVE_SECS", "300"))  # commit notes edited outside the UI
EXTRA_DIRS = os.environ.get("TUTOR_ADD_DIRS", str(Path.home() / "dev")).split(":")
SKILL = Path.home() / ".claude/skills/socratic-tutor/SKILL.md"
PROJECTS = Path.home() / ".claude/projects"

STATE_RE = re.compile(r"<state>\s*(\{.*?\})\s*</state>", re.S)
REMINDER_RE = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
busy = set()
busy_lock = threading.Lock()


def system_prompt(sess):
    skill = SKILL.read_text()
    skill = re.sub(r"\A---.*?---\s*", "", skill, flags=re.S)  # drop frontmatter
    return (skill + "\n\n" + (APP / "prompt.md").read_text() +
            f"\n\nThis session's workspace: {sess['workspace']}\n")


def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            claude_sid TEXT NOT NULL UNIQUE,
            cwd TEXT,                      -- where `claude --resume` must run; NULL = ROOT
            workspace TEXT,                -- this session's code dir, with RUN.md
            started INTEGER NOT NULL DEFAULT 0,
            state TEXT,
            created TEXT DEFAULT CURRENT_TIMESTAMP,
            updated TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY,
            session_id INTEGER NOT NULL REFERENCES sessions(id),
            role TEXT NOT NULL,            -- user | assistant | export | error
            content TEXT NOT NULL,
            cost REAL,
            created TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)
    if "workspace" not in [r[1] for r in conn.execute("PRAGMA table_info(sessions)")]:
        conn.execute("ALTER TABLE sessions ADD COLUMN workspace TEXT")
    return conn


def make_workspace(title, day=None, src=None):
    """Create sessions/<date>-<slug>/ (or move `src` there) and return its path."""
    day = day or date.today()
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:50] or "session"
    ws = SESSIONS / f"{day.isoformat()}-{slug}"
    n = 2
    while ws.exists():
        ws = SESSIONS / f"{day.isoformat()}-{slug}-{n}"
        n += 1
    if src:
        SESSIONS.mkdir(parents=True, exist_ok=True)
        Path(src).rename(ws)
    else:
        ws.mkdir(parents=True)
    (VAULT / "Workspaces").parent.mkdir(parents=True, exist_ok=True)
    if not (VAULT / "Workspaces").exists():
        (VAULT / "Workspaces").symlink_to("../sessions")
    return str(ws)


def split_state(text):
    """Strip <state> blocks from a reply; return (text, last state as JSON string or None)."""
    states = STATE_RE.findall(text)
    state = None
    if states:
        try:
            state = json.dumps(json.loads(states[-1]))
        except json.JSONDecodeError:
            pass
    return STATE_RE.sub("", text).strip(), state


def stream_claude(sess, prompt, emit):
    """One Claude Code turn, streamed. Calls emit(event) as it goes; returns (parts, cost).
    parts are ("text", str) or ("tool", {"id", "name", "input", "output"}) in order."""
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--include-partial-messages", "--permission-mode", PERMISSION_MODE,
           "--append-system-prompt", system_prompt(sess)]
    for d in EXTRA_DIRS + [str(ROOT)]:
        cmd += ["--add-dir", d]
    cmd += ["--resume" if sess["started"] else "--session-id", sess["claude_sid"]]
    p = subprocess.Popen(cmd, cwd=sess["cwd"] or ROOT, stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    watchdog = threading.Timer(1800, p.kill)
    watchdog.start()
    parts, tools, final, junk = [], {}, None, []
    try:
        for line in p.stdout:
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                junk.append(line)
                continue
            kind = d.get("type")
            if d.get("parent_tool_use_id"):     # a subagent's own traffic
                continue
            if kind == "stream_event":
                e = d["event"]
                if e.get("type") == "content_block_delta" and e["delta"].get("type") == "text_delta":
                    emit({"t": "text", "d": e["delta"]["text"]})
            elif kind == "assistant":
                for c in d["message"]["content"]:
                    if c["type"] == "text":
                        parts.append(("text", c["text"]))
                    elif c["type"] == "tool_use":
                        tool = {"id": c["id"], "name": c["name"], "input": c["input"], "output": None}
                        tools[c["id"]] = tool
                        parts.append(("tool", tool))
                        emit({"t": "tool", "name": c["name"], "input": c["input"]})
            elif kind == "user":
                for c in d["message"]["content"]:
                    if isinstance(c, dict) and c.get("type") == "tool_result" and c["tool_use_id"] in tools:
                        out = c.get("content")
                        if isinstance(out, list):
                            out = "\n".join(x.get("text", "") for x in out if isinstance(x, dict))
                        out = str(out or "")[:8000]
                        tools[c["tool_use_id"]]["output"] = out
                        emit({"t": "result", "output": out, "error": bool(c.get("is_error"))})
            elif kind == "rate_limit_event":
                LIMITS.write_text(json.dumps(d["rate_limit_info"] | {"seen": d.get("written_at")}))
                emit({"t": "limits"})
            elif kind == "result":
                final = d
    finally:
        p.wait()
        watchdog.cancel()
    if final is None or (final.get("is_error") and not parts):
        msg = (final or {}).get("result") or "".join(junk[-20:]).strip() or f"claude exited {p.returncode}"
        raise RuntimeError(msg)
    return parts, final.get("total_cost_usd")


def turn(sid, role, prompt, shown, emit):
    """Store the user's message, stream a Claude turn, store the reply. Caller holds `busy`."""
    conn = db()
    sess = conn.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone()
    if shown is not None:
        conn.execute("INSERT INTO messages(session_id, role, content) VALUES (?,?,?)",
                     (sid, "user", shown))
        conn.commit()
    if not sess["started"]:
        prior = conn.execute("SELECT role, content FROM messages WHERE session_id=? "
                             "AND role IN ('user','assistant') ORDER BY id", (sid,)).fetchall()
        prior = prior[:-1] if shown is not None else prior   # minus the message just added
        if prior:
            hist = "\n\n".join(f"[{r['role']}]\n{r['content']}" for r in prior)
            prompt = ("This session continues an earlier tutoring conversation, imported below. "
                      "Pick up exactly where it left off (same skill map, same pending question).\n\n"
                      f"<earlier-conversation>\n{hist}\n</earlier-conversation>\n\n{prompt}")
    try:
        parts, cost = stream_claude(sess, prompt, emit)
    except RuntimeError as e:
        if not sess["started"]:  # first call may have half-created the session; start fresh
            conn.execute("UPDATE sessions SET claude_sid=? WHERE id=?", (str(uuid.uuid4()), sid))
        conn.execute("INSERT INTO messages(session_id, role, content) VALUES (?,?,?)",
                     (sid, "error", str(e)))
        conn.commit()
        record(sid, "error")
        return emit({"t": "error", "error": str(e)})
    state, rows = sess["state"], []
    for kind, val in parts:
        if kind == "tool":
            rows.append(("tool", json.dumps({k: val[k] for k in ("name", "input", "output")})))
            continue
        text, s = split_state(val)
        state = s or state
        if text:
            rows.append((role, text))
    for i, (r, content) in enumerate(rows):
        conn.execute("INSERT INTO messages(session_id, role, content, cost) VALUES (?,?,?,?)",
                     (sid, r, content, cost if i == len(rows) - 1 else None))
    conn.execute("UPDATE sessions SET started=1, state=?, updated=CURRENT_TIMESTAMP WHERE id=?",
                 (state, sid))
    conn.commit()
    emit({"t": "done"})
    record(sid, "export" if role == "export" else "turn")


def save_board(sess, body):
    """The learner's scratch pad: whiteboard.json (shapes, editable) + whiteboard.png (render).
    Never sent to Claude: images cost tokens on every later turn."""
    ws = Path(sess["workspace"])
    data = {k: body[k] for k in ("paper", "theme", "height") if k in body} | {"shapes": body.get("shapes", [])}
    shapes = data.pop("shapes")   # one shape per line, so git diffs stay readable
    head = json.dumps(data)[1:-1]
    Path(ws, "whiteboard.json").write_text(
        "{" + (head + ", " if head else "") + '"shapes": [\n' + ",\n".join(map(json.dumps, shapes)) + "\n]}\n")
    png = body.get("png") or ""
    if png.startswith("data:image/png;base64,"):
        Path(ws, "whiteboard.png").write_bytes(base64.b64decode(png.split(",", 1)[1]))


def with_shell_context(conn, sid, text):
    """Prefix the commands the learner ran since Claude last spoke, so the tutor sees them."""
    last = conn.execute("SELECT COALESCE(MAX(id), 0) FROM messages WHERE session_id=? "
                        "AND role IN ('assistant','export','tool')", (sid,)).fetchone()[0]
    runs = [json.loads(r[0]) for r in conn.execute(
        "SELECT content FROM messages WHERE session_id=? AND role='shell' AND id>? ORDER BY id",
        (sid, last))]
    if not runs:
        return text
    def one(r):
        if "src" not in r:
            return f"```\n$ {r['cmd']}\n{r['output']}(exit {r['code']})\n```"
        return (f"```{r['lang']}\n{r['src'].rstrip()}\n```\noutput (exit {r['code']}):\n"
                f"```\n{r['output'].rstrip() or '(no output)'}\n```")
    ctx = "\n\n".join(one(r) for r in runs)
    return f"[Code I ran in the session's directory since your last reply (commands and inline cells):]\n{ctx}\n\n{text}"


def run_proc(argv, cwd, timeout=120):
    """(combined output, exit code); stdout and stderr interleaved as the program wrote them."""
    try:
        p = subprocess.run(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout)
        out, code = p.stdout.decode(errors="replace"), p.returncode
    except subprocess.TimeoutExpired as e:
        out, code = (e.stdout or b"").decode(errors="replace") + f"\n[killed after {timeout}s]\n", -9
    except OSError as e:
        out, code = f"[could not start {argv[0]}: {e}]\n", -1
    if len(out) > 20000:
        out = out[:10000] + "\n[... truncated ...]\n" + out[-10000:]
    return out, code


def run_shell(sess, cmd):
    out, code = run_proc(["bash", "-lc", cmd], sess["cwd"] or ROOT)
    return {"cmd": cmd, "output": out, "code": code}


# Inline code cells: a fenced block in the chat (or a scratch cell) run in place.
# Source goes to <workspace>/build/cells/cell-<id>.<ext> (build/ is git-ignored); it runs with the
# session's cwd, like !cmd, so relative paths mean the same thing as in the tutor's own commands.
CELL_LANGS = {   # lang: (extension, compile argv or None, run argv); {src} and {bin} are filled in
    "python": (".py", None, ["python3", "-u", "{src}"]),
    "c":      (".c", ["cc", "-std=gnu17", "-O1", "-g", "-Wall", "-Wextra", "-o", "{bin}", "{src}", "-lm"], ["{bin}"]),
    "cpp":    (".cpp", ["c++", "-std=c++20", "-O1", "-g", "-Wall", "-Wextra", "-o", "{bin}", "{src}"], ["{bin}"]),
    "js":     (".mjs", None, ["node", "{src}"]),
    "rust":   (".rs", ["rustc", "--edition", "2021", "-g", "-o", "{bin}", "{src}"], ["{bin}"]),
    "go":     (".go", None, ["go", "run", "{src}"]),
}


def run_cell(sess, lang, src, cell):
    cell = re.sub(r"[^\w-]", "", cell)[:40] or "scratch"
    if lang == "sh":
        cmd = "\n".join(re.sub(r"^\$ ", "", l) for l in src.split("\n")).strip()
        out, code = run_proc(["bash", "-lc", cmd], sess["cwd"] or ROOT)
    else:
        ext, build, runv = CELL_LANGS[lang]
        base = Path(sess["workspace"] or sess["cwd"] or ROOT) / "build" / "cells"
        base.mkdir(parents=True, exist_ok=True)
        path, binp = base / f"cell-{cell}{ext}", base / f"cell-{cell}"
        path.write_text(src if src.endswith("\n") else src + "\n")
        fill = lambda argv: [a.format(src=path, bin=binp) for a in argv]
        out, code = "", 0
        if build:
            out, code = run_proc(fill(build), sess["cwd"] or ROOT, timeout=90)
            if code:
                out = f"[compile failed]\n{out}"
        if not code:
            ran, code = run_proc(fill(runv), sess["cwd"] or ROOT)
            out += ran
    label = src.strip().split("\n")[0][:80] if lang == "sh" else f"{lang} cell"
    return {"cmd": label, "lang": lang, "src": src, "cell": cell, "output": out, "code": code}


git_lock = threading.Lock()


def git_commit(msg):
    """Commit everything in the repo, then push in the background. Best effort."""
    with git_lock:
        try:
            subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True, capture_output=True)
            if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode == 0:
                return
            subprocess.run(["git", "commit", "-q", "-m", msg], cwd=ROOT, check=True,
                           capture_output=True)
        except (subprocess.CalledProcessError, OSError) as e:
            print(f"git commit failed: {getattr(e, 'stderr', b'') or e}")
            return
    if GIT_PUSH:
        threading.Thread(target=git_push).start()   # non-daemon: CLI waits for the push


def git_push():
    with git_lock:
        p = subprocess.run(["git", "push", "-q"], cwd=ROOT, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=120)
        if p.returncode:
            print(f"git push failed (will retry on the next commit): {p.stderr.strip()}")


def autosave():
    """Notes written directly in Obsidian never pass through a turn; pick them up periodically."""
    while True:
        time.sleep(AUTOSAVE_SECS)
        try:
            write_index(db())
            git_commit("notes: autosave")
        except Exception as e:  # keep the loop alive whatever happens
            print(f"autosave failed: {e}", flush=True)


def write_transcript(conn, sid):
    """Mirror the session into <workspace>/TRANSCRIPT.md: the git-tracked, Obsidian-readable record."""
    sess = conn.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone()
    if not sess["workspace"]:
        return
    who = {"user": "**You**", "assistant": "**Tutor**", "export": "**Export**", "error": "**Error**"}
    out = [f"---\ntitle: \"{sess['title']}\"\ntags: [transcript]\ncreated: {sess['created']}\n"
           f"state: {sess['state'] or 'null'}\n---\n\n# {sess['title']}\n"]
    for m in conn.execute("SELECT role, content, created FROM messages WHERE session_id=? ORDER BY id", (sid,)):
        if m["role"] in ("tool", "shell"):
            r = json.loads(m["content"])
            head = (f"Tutor ran {r['name']}: `{json.dumps(r['input'])[:150]}`" if m["role"] == "tool"
                    else f"You ran a {r['lang']} cell (exit {r['code']})" if r.get("src") and r["lang"] != "sh"
                    else f"You ran `{r['cmd']}` (exit {r['code']})")
            if m["role"] == "shell" and r.get("src") and r["lang"] != "sh":
                src = r["src"].rstrip().replace("```", "ʼʼʼ")
                out.append(f"> [!example]- {head}\n" + "\n".join("> " + l for l in f"```{r['lang']}\n{src}\n```".split("\n")) + "\n")
                head = "Output"
            body = (r.get("output") or "").rstrip().replace("```", "ʼʼʼ")
            out.append(f"> [!example]- {head}\n" + "\n".join("> " + l for l in f"```\n{body}\n```".split("\n")) + "\n")
        else:
            out.append(f"{who.get(m['role'], m['role'])} · {m['created']}\n\n{m['content']}\n")
    Path(sess["workspace"], "TRANSCRIPT.md").write_text("\n".join(out))


def frontmatter(path):
    m = re.match(r"---\n(.*?)\n---", path.read_text(errors="replace"), re.S)
    return dict(re.findall(r"^(\w+):\s*(.*)$", m.group(1), re.M)) if m else {}


def write_index(conn):
    """vault/INDEX.md: one line per session and topic, so agents read one small file
    instead of searching. Deterministic; no LLM involved."""
    lines = ["---\ntags: [index]\n---\n", "# Index", "",
             "Generated by tutor/server.py on every change; do not edit. "
             "Search: `python3 ~/dev/experiments/tutor/server.py search <terms>`.", "", "## Sessions", ""]
    notes = {p.stem: p for p in (VAULT / "Sessions").glob("*.md")}
    for s in conn.execute("SELECT * FROM sessions ORDER BY created DESC"):
        ws = Path(s["workspace"] or "")
        try:
            st = json.loads(s["state"] or "null") or {}
        except json.JSONDecodeError:
            st = {}
        skills = ", ".join(f"{k['name']} {'?' if k.get('level') is None else k['level']}/5"
                           for k in st.get("skills", []))
        links = [f"[[Workspaces/{ws.name}/{f}|{f.lower()}]]" for f in ("RUN", "TRANSCRIPT")
                 if (ws / f"{f}.md").exists()]
        links += [f"[[Sessions/{n}|note]]" for n in notes if n.endswith(" " + s["title"].replace("/", ""))]
        lines.append(f"- {s['created'][:10]} **{s['title']}** (#{s['id']}) {' · '.join(links)}"
                     + (f"\n  - {skills}" if skills else ""))
    lines += ["", "## Topics", ""]
    for p in sorted((VAULT / "Topics").glob("*.md")):
        lines.append(f"- [[Topics/{p.stem}|{p.stem}]]: {frontmatter(p).get('summary', '').strip(chr(34))}")
    (VAULT / "INDEX.md").write_text("\n".join(lines) + "\n")


def search(terms, per_file=3, width=160, max_files=15):
    """Compact search over notes, RUN.md and transcripts: a few short lines per file."""
    pat = re.compile("|".join(map(re.escape, terms)), re.I)
    files = sorted([*VAULT.rglob("*.md"), *SESSIONS.glob("*/*.md")],
                   key=lambda p: p.stat().st_mtime, reverse=True)
    seen, shown = set(), 0
    for p in files:
        rp = p.resolve()
        if rp in seen or p.name == "INDEX.md" or "Workspaces" in p.parts:
            continue
        seen.add(rp)
        hits = [(i, l.strip()) for i, l in enumerate(p.read_text(errors="replace").splitlines(), 1)
                if pat.search(l)]
        if not hits:
            continue
        print(f"{p.relative_to(ROOT)} ({len(hits)} hits)")
        for i, l in hits[:per_file]:
            print(f"  {i}: {l[:width]}")
        shown += 1
        if shown == max_files:
            print("... more files match; narrow the terms")
            break


def record(sid, what):
    """After any change to a session: refresh its transcript and the index, then commit."""
    conn = db()
    write_transcript(conn, sid)
    write_index(conn)
    title = conn.execute("SELECT title FROM sessions WHERE id=?", (sid,)).fetchone()[0]
    git_commit(f"tutor: {title}: {what}")


def export_prompt(title, workspace):
    ws_link = f"Workspaces/{Path(workspace).name}/RUN"
    note = f"vault/Sessions/{date.today().isoformat()} {re.sub(r'[\\\\/:*?\"<>|#^\\[\\]]', '', title)}.md"
    return f"""Export this tutoring session to the Obsidian vault at {ROOT}/vault (pause tutoring for this turn).

1. Write `{ROOT}/{note}` (overwrite it if it exists; this may be a re-export). Use YAML
   frontmatter (date, topic, tags, skills as a name->level map), then sections: Summary, Skill
   map (a table), What I can now explain (only what the learner actually demonstrated, not what
   you told them), Misconceptions corrected, Open questions / next steps, Code & experiments
   (paths relative to ~/dev). Use [[wikilinks]] for concepts. Link the session's code with
   [[{ws_link}|RUN.md]] (the vault's Workspaces/ folder is a symlink to {SESSIONS}).
2. For each core concept, create or update `{ROOT}/vault/Topics/<Concept>.md`: a short evergreen
   note in your own words, with frontmatter `summary: <one line, under 120 chars>` (it feeds
   vault/INDEX.md) and a link back to [[{Path(note).stem}]]. Check vault/INDEX.md for existing
   topics first instead of searching. Merge into an existing
   note instead of duplicating, and keep what is already there.

3. If `{workspace}/whiteboard.png` exists, embed it in the session note with
   ![[Workspaces/{Path(workspace).name}/whiteboard.png]]. Do not open the image.
4. Link the full conversation with [[Workspaces/{Path(workspace).name}/TRANSCRIPT|transcript]].
5. Make sure `{workspace}/RUN.md` is complete and up to date (see "Session workspace"),
   and that it links back to [[{Path(note).stem}]].

Reply with only the list of files you wrote. Do not include a state block."""


def read_transcript(claude_sid):
    """Return (cwd, [(role, text)]) from a Claude Code session transcript."""
    files = list(PROJECTS.glob(f"*/{claude_sid}.jsonl"))
    if not files:
        raise SystemExit(f"no transcript for session {claude_sid} under {PROJECTS}")
    cwd, msgs = None, []
    for line in files[0].open():
        d = json.loads(line)
        cwd = cwd or d.get("cwd")
        if d.get("isSidechain") or d.get("isMeta"):
            continue
        content = (d.get("message") or {}).get("content")
        if d.get("type") == "user" and isinstance(content, str):
            text = REMINDER_RE.sub("", content).strip()
            if text:
                msgs.append(("user", text))
        elif d.get("type") == "assistant" and isinstance(content, list):
            text = "\n\n".join(c["text"] for c in content if c.get("type") == "text").strip()
            if not text:
                continue
            if msgs and msgs[-1][0] == "assistant":  # one bubble per turn
                msgs[-1] = ("assistant", msgs[-1][1] + "\n\n" + text)
            else:
                msgs.append(("assistant", text))
    return cwd, msgs


def register(title, state, claude_sid):
    cwd, msgs = read_transcript(claude_sid)
    msgs = [(role, split_state(text)[0]) for role, text in msgs]
    conn = db()
    row = conn.execute("SELECT id FROM sessions WHERE claude_sid=?", (claude_sid,)).fetchone()
    if row:
        sid = row["id"]
        ws = conn.execute("SELECT workspace FROM sessions WHERE id=?", (sid,)).fetchone()[0]
        ws = ws or make_workspace(title)
        conn.execute("UPDATE sessions SET title=?, cwd=?, workspace=?, started=1, "
                     "state=COALESCE(?, state), updated=CURRENT_TIMESTAMP WHERE id=?",
                     (title, cwd, ws, state, sid))
        conn.execute("DELETE FROM messages WHERE session_id=? AND role IN ('user','assistant')", (sid,))
    else:
        ws = make_workspace(title)
        sid = conn.execute("INSERT INTO sessions(title, claude_sid, cwd, workspace, started, state) "
                           "VALUES (?,?,?,?,1,?)", (title, claude_sid, cwd, ws, state)).lastrowid
    conn.executemany("INSERT INTO messages(session_id, role, content) VALUES (?,?,?)",
                     [(sid, role, text) for role, text in msgs])
    conn.commit()
    record(sid, "register")
    print(f"registered session {sid} ({len(msgs)} messages) -> http://{HOST}:{PORT}/#{sid}")
    print(f"workspace (put code + RUN.md here): {ws}")


def adopt(src, title):
    """Turn an existing experiment directory into a session (no conversation yet)."""
    src = Path(src).resolve()
    if not src.is_dir():
        raise SystemExit(f"not a directory: {src}")
    day = date.fromtimestamp(min(f.stat().st_mtime for f in [src, *src.rglob("*")]))
    ws = make_workspace(title, day, src) if src.parent != SESSIONS else str(src)
    conn = db()
    sid = conn.execute("INSERT INTO sessions(title, claude_sid, cwd, workspace) VALUES (?,?,?,?)",
                       (title, str(uuid.uuid4()), ws, ws)).lastrowid
    conn.commit()
    record(sid, "adopt existing experiment")
    print(f"adopted as session {sid}: {ws}")


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")   # always pick up a redeployed UI
        self.end_headers()
        self.wfile.write(data)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        parts = self.path.strip("/").split("/")
        if self.path == "/":
            return self.send(200, (APP / "index.html").read_bytes(), "text/html; charset=utf-8")
        if parts[0] == "vendor" and len(parts) == 2 and (APP / "vendor" / parts[1]).is_file():
            return self.send(200, (APP / "vendor" / parts[1]).read_bytes(), "text/javascript")
        if parts == ["api", "limits"]:
            return self.send(200, json.loads(LIMITS.read_text()) if LIMITS.exists() else {})
        conn = db()
        if parts == ["api", "sessions"]:
            rows = conn.execute("SELECT id, title, state, updated FROM sessions ORDER BY updated DESC")
            return self.send(200, [dict(r) | {"busy": r["id"] in busy} for r in rows])
        if len(parts) >= 5 and parts[:2] == ["api", "sessions"] and parts[3] == "ws":
            sess = conn.execute("SELECT workspace FROM sessions WHERE id=?", (int(parts[2]),)).fetchone()
            if sess and sess["workspace"]:
                ws = Path(sess["workspace"]).resolve()
                f = ws.joinpath(*[unquote(p) for p in parts[4:]]).resolve()
                if f.is_relative_to(ws) and f.is_file():
                    ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
                    return self.send(200, f.read_bytes(), ctype)
            return self.send(404, {"error": "not found"})
        if len(parts) == 4 and parts[:2] == ["api", "sessions"] and parts[3] == "board":
            sess = conn.execute("SELECT workspace FROM sessions WHERE id=?", (int(parts[2]),)).fetchone()
            f = Path(sess["workspace"] or "/nonexistent", "whiteboard.json") if sess else None
            return self.send(200, json.loads(f.read_text()) if f and f.exists() else {"shapes": []})
        if len(parts) == 3 and parts[:2] == ["api", "sessions"]:
            sid = int(parts[2])
            sess = conn.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone()
            if not sess:
                return self.send(404, {"error": "no such session"})
            msgs = conn.execute("SELECT role, content, cost, created FROM messages "
                                "WHERE session_id=? ORDER BY id", (sid,))
            cost = conn.execute("SELECT SUM(cost) FROM messages WHERE session_id=?", (sid,)).fetchone()[0]
            return self.send(200, dict(sess) | {"busy": sid in busy, "cost": cost or 0,
                                                "messages": [dict(m) for m in msgs]})
        self.send(404, {"error": "not found"})

    def stream(self, sid, fn):
        """Run fn(emit) as an NDJSON stream, holding the session's busy flag."""
        with busy_lock:
            if sid in busy:
                return self.send(409, {"error": "this session is already waiting on Claude"})
            busy.add(sid)
        try:
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            gone = False

            def emit(ev):
                nonlocal gone
                if gone:
                    return          # browser left; keep going so the turn is still stored
                try:
                    self.wfile.write((json.dumps(ev) + "\n").encode())
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    gone = True
            fn(emit)
        finally:
            with busy_lock:
                busy.discard(sid)

    def do_POST(self):
        parts = self.path.strip("/").split("/")
        if parts == ["api", "sessions"]:
            title = (self.body().get("title") or "").strip() or "Untitled"
            ws = make_workspace(title)
            conn = db()
            cur = conn.execute("INSERT INTO sessions(title, claude_sid, cwd, workspace) VALUES (?,?,?,?)",
                               (title, str(uuid.uuid4()), ws, ws))
            conn.commit()
            record(cur.lastrowid, "new session")
            return self.send(200, {"id": cur.lastrowid})
        if len(parts) == 4 and parts[:2] == ["api", "sessions"]:
            sid = int(parts[2])
            conn = db()
            sess = conn.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone()
            if not sess:
                return self.send(404, {"error": "no such session"})
            if parts[3] == "message":
                body = self.body()
                text = (body.get("text") or "").strip()
                if not text:
                    return self.send(400, {"error": "empty message"})
                prompt = with_shell_context(conn, sid, text)
                return self.stream(sid, lambda emit: turn(sid, "assistant", prompt, text, emit))
            if parts[3] == "board":
                save_board(sess, self.body())
                return self.send(200, {"ok": True})
            if parts[3] == "export":
                (VAULT / "Sessions").mkdir(parents=True, exist_ok=True)
                (VAULT / "Topics").mkdir(parents=True, exist_ok=True)
                prompt = export_prompt(sess["title"], sess["workspace"])
                return self.stream(sid, lambda emit: turn(sid, "export", prompt, None, emit))
            if parts[3] == "shell":
                cmd = (self.body().get("cmd") or "").strip()
                if not cmd:
                    return self.send(400, {"error": "empty command"})
                run = run_shell(sess, cmd)
                conn.execute("INSERT INTO messages(session_id, role, content) VALUES (?,?,?)",
                             (sid, "shell", json.dumps(run)))
                conn.execute("UPDATE sessions SET updated=CURRENT_TIMESTAMP WHERE id=?", (sid,))
                conn.commit()
                record(sid, f"ran {cmd[:60]}")
                return self.send(200, run)
            if parts[3] == "exec":
                body = self.body()
                lang, src = body.get("lang"), body.get("src") or ""
                if lang != "sh" and lang not in CELL_LANGS:
                    return self.send(400, {"error": f"can't run {lang!r} cells"})
                if not src.strip():
                    return self.send(400, {"error": "empty cell"})
                run = run_cell(sess, lang, src, str(body.get("cell") or ""))
                cur = conn.execute("INSERT INTO messages(session_id, role, content) VALUES (?,?,?)",
                                   (sid, "shell", json.dumps(run)))
                conn.execute("UPDATE sessions SET updated=CURRENT_TIMESTAMP WHERE id=?", (sid,))
                conn.commit()
                record(sid, f"ran {run['cmd'][:60]}")
                return self.send(200, run | {"id": cur.lastrowid})
        self.send(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="serve",
                    choices=["serve", "register", "export-instructions", "adopt", "search", "index"])
    ap.add_argument("dir", nargs="*", help="adopt: experiment directory; search: terms")
    ap.add_argument("--title", default="Untitled")
    ap.add_argument("--state", help="skill-map JSON, same shape as the <state> block")
    ap.add_argument("--sid", default=os.environ.get("CLAUDE_CODE_SESSION_ID"),
                    help="Claude Code session id (default: $CLAUDE_CODE_SESSION_ID)")
    a = ap.parse_args()
    if a.cmd == "adopt":
        adopt(a.dir[0], a.title)
    elif a.cmd == "search":
        search(a.dir)
    elif a.cmd == "index":
        write_index(db())
    elif a.cmd == "register":
        if not a.sid:
            raise SystemExit("no --sid and CLAUDE_CODE_SESSION_ID is unset")
        register(a.title, json.dumps(json.loads(a.state)) if a.state else None, a.sid)
    elif a.cmd == "export-instructions":
        row = db().execute("SELECT title, workspace FROM sessions WHERE claude_sid=?", (a.sid,)).fetchone()
        if not row:
            raise SystemExit("this session is not registered yet: run `register` first")
        (VAULT / "Sessions").mkdir(parents=True, exist_ok=True)
        (VAULT / "Topics").mkdir(parents=True, exist_ok=True)
        print(export_prompt(row["title"], row["workspace"]))
    else:
        db().close()
        threading.Thread(target=autosave, daemon=True).start()
        print(f"tutor on http://{HOST}:{PORT}  (default cwd for Claude: {ROOT})", flush=True)
        ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
