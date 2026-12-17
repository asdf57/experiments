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
import sys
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
# Tutor turns run on Sonnet: several times cheaper than Opus and plenty for Socratic tutoring.
# The learner can send a single message with Opus from the page. TUTOR_MODEL changes the default.
MODEL = os.environ.get("TUTOR_MODEL", "sonnet")
MODELS = {"sonnet", "opus", "haiku"}
PROJECTS = Path.home() / ".claude/projects"

STATE_RE = re.compile(r"<state>\s*(\{.*?\})\s*</state>", re.S)
REMINDER_RE = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
busy = set()
busy_lock = threading.Lock()


def system_prompt(sess):
    skill = SKILL.read_text()
    skill = re.sub(r"\A---.*?---\s*", "", skill, flags=re.S)  # drop frontmatter
    extra = (APP / "prompt-stream.md").read_text() if sess["kind"] == "stream" else ""
    return (skill + "\n\n" + (APP / "prompt.md").read_text() + extra +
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
    # the stream (STREAM.md): one session of kind 'stream'; its turns are tagged with branches
    if "kind" not in [r[1] for r in conn.execute("PRAGMA table_info(sessions)")]:
        conn.execute("ALTER TABLE sessions ADD COLUMN kind TEXT NOT NULL DEFAULT 'session'")
    cols = [r[1] for r in conn.execute("PRAGMA table_info(messages)")]
    if "branch_id" not in cols:
        conn.execute("ALTER TABLE messages ADD COLUMN branch_id INTEGER")
        conn.execute("ALTER TABLE messages ADD COLUMN meta TEXT")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS branches (
            id INTEGER PRIMARY KEY,
            session_id INTEGER NOT NULL REFERENCES sessions(id),
            title TEXT NOT NULL,
            parent_id INTEGER REFERENCES branches(id),
            status TEXT NOT NULL DEFAULT 'open',   -- open | paused | resolved
            summary TEXT NOT NULL DEFAULT '',
            left_off TEXT NOT NULL DEFAULT '',
            notes TEXT NOT NULL DEFAULT '{}',      -- {insights, open_questions, misconceptions}
            upto INTEGER NOT NULL DEFAULT 0,       -- last message id the librarian has summarized
            created TEXT DEFAULT CURRENT_TIMESTAMP,
            updated TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS links (
            a INTEGER NOT NULL REFERENCES branches(id),
            b INTEGER NOT NULL REFERENCES branches(id),
            kind TEXT NOT NULL DEFAULT 'relates',  -- relates | prereq (a before b) | contrasts | example (a of b)
            note TEXT,
            PRIMARY KEY (a, b, kind)
        );
        CREATE TABLE IF NOT EXISTS skills (
            name TEXT PRIMARY KEY,
            level INTEGER,                         -- 0-5, NULL = undiagnosed
            branch_id INTEGER REFERENCES branches(id),
            updated TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS messages_branch ON messages(branch_id);
        CREATE TABLE IF NOT EXISTS reviews (       -- every graded recall, to measure retention over time
            id INTEGER PRIMARY KEY,
            branch_id INTEGER NOT NULL REFERENCES branches(id),
            grade TEXT NOT NULL,                   -- again | hard | good | easy
            was_due INTEGER NOT NULL,              -- 1 = scheduled review, 0 = recalled early
            stability_before REAL, stability_after REAL,
            at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS terms (         -- the learner's glossary: suggested per turn, or picked from the chat
            id INTEGER PRIMARY KEY,
            session_id INTEGER NOT NULL REFERENCES sessions(id),
            term TEXT NOT NULL,
            kind TEXT,                             -- concept | command | function | constant | flag | file | reference | note
            definition TEXT, example TEXT,
            branch_id INTEGER REFERENCES branches(id),
            msg_id INTEGER,                        -- the message it came from
            status TEXT NOT NULL DEFAULT 'suggested',  -- suggested | defining | saved | dismissed
            created TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS lessons (       -- lessons planned from the learner's own questions
            id INTEGER PRIMARY KEY,
            session_id INTEGER NOT NULL REFERENCES sessions(id),
            title TEXT NOT NULL,
            plan TEXT NOT NULL,                    -- JSON: goal, minutes, steps [{title, goal, questions, check, activity}], left_out
            status TEXT NOT NULL DEFAULT 'planned',  -- planned | active | done
            step INTEGER NOT NULL DEFAULT 0,       -- index of the step in progress
            created TEXT DEFAULT CURRENT_TIMESTAMP,
            updated TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS questions (     -- questions jotted mid-study, filed for later
            id INTEGER PRIMARY KEY,
            session_id INTEGER NOT NULL REFERENCES sessions(id),
            text TEXT NOT NULL,                    -- what the learner typed
            title TEXT, question TEXT, context TEXT,   -- filed: short title, self-contained question, note for the tutor
            branch_id INTEGER REFERENCES branches(id), -- the branch it belongs to (NULL: needs a new one)
            new_branch TEXT, related TEXT, concepts TEXT,
            status TEXT NOT NULL DEFAULT 'filing', -- filing | open | asked | answered | dismissed
            msg_id INTEGER,                        -- the message that asked it
            created TEXT DEFAULT CURRENT_TIMESTAMP,
            updated TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)
    if "due" not in [r[1] for r in conn.execute("PRAGMA table_info(branches)")]:
        conn.execute("ALTER TABLE branches ADD COLUMN stability REAL")   # days until recall gets shaky
        conn.execute("ALTER TABLE branches ADD COLUMN due TEXT")         # next review (UTC 'YYYY-MM-DD HH:MM:SS')
        conn.execute("ALTER TABLE branches ADD COLUMN reps INTEGER NOT NULL DEFAULT 0")
        conn.execute("ALTER TABLE branches ADD COLUMN lapses INTEGER NOT NULL DEFAULT 0")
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


def stream_claude(sess, prompt, emit, model=None):
    """One Claude Code turn, streamed. Calls emit(event) as it goes; returns (parts, cost).
    parts are ("text", str) or ("tool", {"id", "name", "input", "output"}) in order."""
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--include-partial-messages", "--permission-mode", PERMISSION_MODE,
           "--append-system-prompt", system_prompt(sess),
           "--model", model or MODEL,
           # no MCP servers: the tutor never uses the user's connectors (Gmail, Drive, ...), and
           # their tool definitions would otherwise ride along in every turn's context
           "--strict-mcp-config"]
    for d in EXTRA_DIRS + [str(ROOT)]:
        cmd += ["--add-dir", d]
    if sess["kind"] in ("stream", "export"):   # memory is rebuilt every turn (build_context): nothing to resume
        cmd += ["--no-session-persistence"]
    else:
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


def turn(sid, role, prompt, shown, emit, model=None):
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
        parts, cost = stream_claude(sess, prompt, emit, model)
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
    titles = {b["id"]: b["title"] for b in conn.execute("SELECT id, title FROM branches WHERE session_id=?", (sid,))}
    for m in conn.execute("SELECT role, content, created, branch_id FROM messages WHERE session_id=? ORDER BY id", (sid,)):
        if m["role"] == "review":
            r = json.loads(m["content"])
            out.append(f"> [!question]- Review ({r.get('grade')}): {r.get('question')}\n> **You:** {r.get('answer') or '(did not know)'}"
                       f"\n>\n> {r.get('feedback')}\n")
            continue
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
            tag = f" · ⑂ {titles[m['branch_id']]}" if m["branch_id"] in titles else ""
            out.append(f"{who.get(m['role'], m['role'])} · {m['created']}{tag}\n\n{m['content']}\n")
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
    branches = conn.execute("SELECT * FROM branches ORDER BY updated DESC").fetchall()
    if branches:
        lines += ["", "## Stream branches", ""]
        for b in branches:
            lines.append(f"- [[Branches/{note_name(b)}|{b['title']}]] (#{b['id']}, {b['status']})"
                         + (f": {b['left_off'][:140]}" if b["left_off"] else ""))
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


# ---------------------------------------------------------------------------------------------
# The stream (STREAM.md): one timeline, many branches. Memory is rebuilt every turn from SQLite.

BRANCHES = VAULT / "Branches"
STOP = set("""a an and are as at be but by can do does for from had has have how i if in into is it its
just like me my no not of on or so that the then there these this to was we what when where which
who why will with would you your about also any been could did get got just more most much only other
our out over same should some such than them they too very want way well were yes""".split())
librarian_lock = threading.Lock()


def ensure_stream(conn):
    row = conn.execute("SELECT * FROM sessions WHERE kind='stream'").fetchone()
    if row:
        return row
    ws = SESSIONS / "stream"
    ws.mkdir(parents=True, exist_ok=True)
    if not (ws / "RUN.md").exists():
        (ws / "RUN.md").write_text('---\nsession: "Stream"\ntags: [workspace]\n---\n\n# Stream workspace\n\n'
                                   "One subfolder per topic; one section per artifact.\n")
    conn.execute("INSERT INTO sessions(title, claude_sid, cwd, workspace, started, kind) VALUES (?,?,?,?,1,'stream')",
                 ("Stream", str(uuid.uuid4()), str(ws), str(ws)))
    conn.commit()
    return conn.execute("SELECT * FROM sessions WHERE kind='stream'").fetchone()


def words(text):
    return {w for w in re.findall(r"[a-z][a-z0-9_+-]{2,}", text.lower()) if w not in STOP}


def branch_dict(b):
    d = dict(b)
    try:
        d["notes"] = json.loads(b["notes"] or "{}")
    except json.JSONDecodeError:
        d["notes"] = {}
    return d


def branch_block(b, full=True):
    """A branch as text for the tutor's context."""
    n = branch_dict(b)["notes"]
    head = f"#{b['id']} {b['title']} [{b['status']}]" + (f" (split from #{b['parent_id']})" if b["parent_id"] else "")
    if not full:
        return f"- {head}" + (f": {b['left_off']}" if b["left_off"] else "")
    out = [f"### {head}"]
    if b["summary"]:
        out.append(b["summary"])
    if b["left_off"]:
        out.append(f"Where we left off: {b['left_off']}")
    for key, label in (("insights", "Learner has shown"), ("misconceptions", "Misconceptions corrected"),
                       ("open_questions", "Open questions")):
        if n.get(key):
            out.append(f"{label}:\n" + "\n".join(f"  - {x}" for x in n[key]))
    return "\n".join(out)


def clip(text, n):
    text = text.strip()
    return text if len(text) <= n else text[:n] + " […]"


def msg_line(m, titles):
    tag = f"[#{m['branch_id']} {titles.get(m['branch_id'], '?')}]" if m["branch_id"] else "[unfiled]"
    who = "learner" if m["role"] == "user" else "tutor"
    return f"{tag} {who}: {clip(m['content'], 1500)}"


def current_branch(conn, sid):
    row = conn.execute("SELECT branch_id FROM messages WHERE session_id=? AND role='user' AND branch_id IS NOT NULL "
                       "ORDER BY id DESC LIMIT 1", (sid,)).fetchone()
    return row[0] if row else None


# Spaced review, Anki-style: one schedule per branch (what the learner showed they understand there).
# The tutor asks one recall question at a time and grades it in its <state>; the interval grows on
# success and shrinks on a lapse. Grades: again (couldn't recall) | hard | good | easy.
GROWTH = {"again": 0.4, "hard": 1.3, "good": 2.5, "easy": 3.5}


def review(conn, bid, grade):
    b = conn.execute("SELECT * FROM branches WHERE id=?", (bid,)).fetchone()
    if not b or grade not in GROWTH:
        return
    was_due = bool(b["due"]) and conn.execute("SELECT ? <= datetime('now')", (b["due"],)).fetchone()[0]
    s0 = b["stability"] or 1.0
    # recalling early is weaker evidence: only full growth when the review was actually due
    g = GROWTH[grade] if was_due or grade == "again" else 1 + (GROWTH[grade] - 1) * 0.4
    s1 = min(365.0, max(0.5, s0 * g))
    conn.execute("UPDATE branches SET stability=?, due=datetime('now', ?), reps=reps+1, lapses=lapses+? WHERE id=?",
                 (s1, f"+{max(1.0, s1) if grade == 'again' else s1:.3f} days", int(grade == "again"), bid))
    conn.execute("INSERT INTO reviews(branch_id, grade, was_due, stability_before, stability_after) VALUES (?,?,?,?,?)",
                 (bid, grade, int(was_due), s0, s1))


def due_branches(conn, sid, q=frozenset(), cur=None, limit=3):
    """Due branches, most relevant to the current message first, then most overdue."""
    rows = conn.execute("SELECT *, (julianday('now') - julianday(due)) AS late FROM branches "
                        "WHERE session_id=? AND due IS NOT NULL AND due <= datetime('now') AND id IS NOT ?",
                        (sid, cur)).fetchall()
    def score(b):
        rel = len(q & words(b["title"] + " " + b["summary"] + " " + b["notes"]))
        return rel * 2 + b["late"] / (b["stability"] or 1)
    return sorted(rows, key=score, reverse=True)[:limit]


REVIEWER = ("You write and grade recall questions for a learner's spaced review in a Socratic tutoring app. "
            "The learner is an adult programmer. Be concrete and short.")


def review_question(conn, sid, early=False, skip=()):
    """The next review card for the focused Review dialog: one recall question about one branch."""
    skip = {as_int(i) for i in skip}
    b = next((x for x in due_branches(conn, sid, limit=1000) if x["id"] not in skip), None)
    if not b and early:   # nothing due: the branches that will be due soonest
        b = next((x for x in conn.execute("SELECT * FROM branches WHERE session_id=? AND due IS NOT NULL "
                                          "ORDER BY due", (sid,)) if x["id"] not in skip), None)
    if not b:
        return None
    past = [json.loads(m["content"]).get("question", "") for m in conn.execute(
        "SELECT content FROM messages WHERE branch_id=? AND role='review' ORDER BY id DESC LIMIT 4", (b["id"],))]
    n = branch_dict(b)["notes"]
    prompt = (f"Topic thread: {b['title']}\nSummary: {b['summary']}\n"
              f"What the learner showed they understand: {json.dumps(n.get('insights', []))}\n"
              f"Misconceptions they corrected: {json.dumps(n.get('misconceptions', []))}\n"
              f"Questions already used in earlier reviews (ask something different): {json.dumps(past)}\n\n"
              "Write ONE recall question the learner must answer from memory in a few sentences. It should "
              "make them retrieve and explain an idea (why or how, or a prediction about a concrete case), not "
              "recognize a definition. Target a misconception they corrected if there is one. No hints in the "
              "question. answer_key: the essential points a good answer contains.")
    q = quick_json(prompt, {"type": "object", "required": ["question", "answer_key"], "properties": {
        "question": {"type": "string"}, "answer_key": {"type": "string"}}}, REVIEWER, model="sonnet")
    due_n = conn.execute("SELECT COUNT(*) FROM branches WHERE session_id=? AND due <= datetime('now')", (sid,)).fetchone()[0]
    return {"branch": b["id"], "title": b["title"], "due": due_n, "stability": b["stability"] or 1} | q


def review_feedback(question, key, answer):
    prompt = (f"Question: {question}\nAnswer key: {key}\nLearner's answer: {answer or '(no answer: they did not know)'}\n\n"
              "Give feedback in 2-4 sentences: what they got right, what is missing or wrong, and the key idea "
              "stated plainly so they remember it. Suggest a grade: again (wrong, missing or did not know), hard "
              "(partly right or needed effort), good (correct), easy (correct, complete and fluent).")
    return quick_json(prompt, {"type": "object", "required": ["feedback", "grade"], "properties": {
        "feedback": {"type": "string"}, "grade": {"type": "string", "enum": list(GROWTH)}}}, REVIEWER, model="sonnet")


def build_context(conn, sid, text, hint, asking=None):
    """The tutor's memory for one turn. Returns (context text, ids of branches loaded in full)."""
    branches = {b["id"]: b for b in conn.execute("SELECT * FROM branches WHERE session_id=? ORDER BY updated DESC", (sid,))}
    titles = {i: b["title"] for i, b in branches.items()}
    cur = hint if isinstance(hint, int) and hint in branches else current_branch(conn, sid)
    cur = cur if cur in branches else None
    linked = set()
    if cur:
        for a, b in conn.execute("SELECT a, b FROM links WHERE a=? OR b=?", (cur, cur)):
            linked.add(b if a == cur else a)
        if branches[cur]["parent_id"]:
            linked.add(branches[cur]["parent_id"])
        linked |= {i for i, b in branches.items() if b["parent_id"] == cur}
    q = words(text)
    scored = []
    for i, b in branches.items():
        if i == cur:
            continue
        overlap = len(q & words(b["title"])) * 2 + len(q & words(b["summary"] + " " + b["left_off"] + " " + b["notes"]))
        score = overlap + (3 if i in linked else 0)
        if score:
            scored.append((score, i))
    related = [i for _, i in sorted(scored, reverse=True)[:3]]

    out = ["<memory>", "This is your memory of the whole stream, rebuilt for this turn. The learner sees one "
           "continuous conversation; you see the parts relevant to their message.", ""]
    if branches:
        shown = list(branches.values())[:60]
        out += ["## All branches (most recent first)"] + [branch_block(b, full=False) for b in shown]
        if len(branches) > 60:
            out.append(f"- … {len(branches) - 60} older branches (use recall or search)")
        out.append("")
    else:
        out += ["## Branches", "None yet: this is the first turn of the stream.", ""]
    if hint == "new":
        out += ["The learner asked to start a NEW branch with this message.", ""]
    if cur:
        out += ["## Current branch" + (" (the learner chose to continue it)" if hint == cur else ""),
                branch_block(branches[cur]), ""]
    if related:
        out += ["## Possibly related branches"] + [branch_block(branches[i]) + "\n" for i in related]
    due = due_branches(conn, sid, q, cur)
    ndue = conn.execute("SELECT COUNT(*) FROM branches WHERE session_id=? AND due <= datetime('now')", (sid,)).fetchone()[0]
    if due:
        out += [f"## Due for review ({ndue} due; the most relevant {len(due)} shown)",
                "The learner reviews these in a separate focused Review mode; do NOT quiz them on these in the "
                "stream. Only if their current question directly builds on one of them, ask them to recall that "
                "conclusion first (one line), and grade it in `reviews` once they answer."]
        for b in due:
            n = branch_dict(b)["notes"]
            out.append(f"- #{b['id']} {b['title']} (interval {b['stability'] or 1:.1f} days, "
                       f"{b['late']:.1f} days overdue, {b['reps']} reviews, {b['lapses']} lapses)")
            for x in (n.get("insights") or [])[:5]:
                out.append(f"    - showed: {x}")
            for x in (n.get("misconceptions") or [])[:3]:
                out.append(f"    - once believed: {x}")
        out.append("")
    lesson = conn.execute("SELECT * FROM lessons WHERE session_id=? AND status='active' ORDER BY id DESC LIMIT 1",
                          (sid,)).fetchone()
    if lesson:
        out += lesson_block(conn, lesson)
    if asking:
        out += [f"## The learner is now asking parked question #{asking['id']}",
                f"They jotted it earlier: \"{asking['text']}\". Filing note: {asking['context'] or '-'}",
                "Treat it as a fresh question: diagnose what they already think before you teach. List its id in "
                "`answered` once it is settled (now or in a later turn).", ""]
    near = {cur, *related, *linked} - {None}
    parked = [r for r in conn.execute("SELECT * FROM questions WHERE session_id=? AND status IN ('open','asked') "
                                      "ORDER BY id DESC", (sid,)) if not asking or r["id"] != asking["id"]]
    parked.sort(key=lambda r: (r["branch_id"] not in near and not (set(json.loads(r["related"] or "[]")) & near),
                               -len(q & words((r["question"] or r["text"]) + " " + (r["title"] or "")))))
    if parked:
        out += [f"## Questions the learner jotted down to ask later ({len(parked)} open; most relevant first)",
                "Don't derail the current thread for these. When the conversation reaches a point where one becomes "
                "relevant or answerable, bring it up yourself (\"You asked earlier: … Now that we've seen X, what do you "
                "think?\"), at most one per turn. When one is settled, list its id in `answered`."]
        for r in parked[:6]:
            where = f"#{r['branch_id']}" if r["branch_id"] else f"new topic: {r['new_branch'] or '?'}"
            out.append(f"- Q{r['id']} ({where}{', asked' if r['status'] == 'asked' else ''}): "
                       f"{r['question'] or r['text']}" + (f" [note: {r['context']}]" if r["context"] else ""))
        out.append("")
    sk = conn.execute("SELECT name, level, branch_id FROM skills ORDER BY updated DESC LIMIT 80").fetchall()
    if sk:
        out += ["## Skill map (name: level, branch)"] + [
            f"- {r['name']}: {'?' if r['level'] is None else r['level']}" + (f" (#{r['branch_id']})" if r["branch_id"] else "")
            for r in sk] + [""]
    recent = conn.execute("SELECT * FROM messages WHERE session_id=? AND role IN ('user','assistant') "
                          "ORDER BY id DESC LIMIT 9", (sid,)).fetchall()[1:]   # [0] is this message
    seen = {m["id"] for m in recent}
    if cur:
        back = [m for m in conn.execute("SELECT * FROM messages WHERE branch_id=? AND role IN ('user','assistant') "
                                        "ORDER BY id DESC LIMIT 4", (cur,)) if m["id"] not in seen]
        if back:
            out += [f"## Branch #{cur}'s last exchanges before the recent conversation (oldest first)"]
            out += [msg_line(m, titles) for m in reversed(back)] + [""]
    if recent:
        out += ["## Recent conversation (oldest first)"] + [msg_line(m, titles) for m in reversed(recent)] + [""]
    out += [f"To read any branch in full: `python3 {APP}/server.py recall <id>`; to search everything: "
            f"`python3 {APP}/server.py search <terms>`.", "</memory>"]
    return "\n".join(out), [i for i in [cur, *related] if i], cur


def as_int(v):
    try:
        return int(str(v).lstrip("#"))
    except (TypeError, ValueError):
        return None


def apply_state(conn, sid, st, cur, fallback="General"):
    """Apply the tutor's <state> to the stream. Returns the branch id this turn belongs to."""
    exists = lambda i: i and conn.execute("SELECT 1 FROM branches WHERE id=? AND session_id=?", (i, sid)).fetchone()
    b = st.get("branch")
    bid = None
    if isinstance(b, dict) and b.get("new"):
        parent = as_int(b.get("parent"))
        bid = conn.execute("INSERT INTO branches(session_id, title, parent_id) VALUES (?,?,?)",
                           (sid, str(b["new"])[:120], parent if exists(parent) else cur)).lastrowid
    elif exists(as_int(b)):
        bid = as_int(b)
    bid = bid or cur
    if not bid:
        bid = conn.execute("INSERT INTO branches(session_id, title) VALUES (?,?)",
                           (sid, str(st.get("topic") or fallback)[:120])).lastrowid
    conn.execute("UPDATE branches SET status='open', updated=CURRENT_TIMESTAMP WHERE id=?", (bid,))
    for k, v in (st.get("status") or {}).items():
        if exists(as_int(k)) and v in ("open", "paused", "resolved"):
            conn.execute("UPDATE branches SET status=? WHERE id=?", (v, as_int(k)))
    for l in st.get("links") or []:
        a, to = as_int(l.get("from")) or bid, as_int(l.get("to"))
        kind = l.get("kind") if l.get("kind") in ("relates", "prereq", "contrasts", "example") else "relates"
        if a != to and exists(a) and exists(to):
            conn.execute("INSERT OR IGNORE INTO links(a, b, kind, note) VALUES (?,?,?,?)", (a, to, kind, l.get("note")))
    ls = st.get("lesson")
    if isinstance(ls, dict):
        l = conn.execute("SELECT * FROM lessons WHERE session_id=? AND status='active' ORDER BY id DESC LIMIT 1", (sid,)).fetchone()
        if l:
            n = len(json.loads(l["plan"])["steps"])
            step = as_int(ls.get("step"))
            if step is not None:
                conn.execute("UPDATE lessons SET step=?, updated=CURRENT_TIMESTAMP WHERE id=?", (max(0, min(n - 1, step - 1)), l["id"]))
            if ls.get("done"):
                conn.execute("UPDATE lessons SET status='done', step=?, updated=CURRENT_TIMESTAMP WHERE id=?", (n, l["id"]))
    for qid in st.get("answered") or []:
        conn.execute("UPDATE questions SET status='answered', updated=CURRENT_TIMESTAMP WHERE id=? AND session_id=?",
                     (as_int(qid), sid))
    for r in st.get("reviews") or []:
        if exists(as_int(r.get("branch"))):
            review(conn, as_int(r.get("branch")), str(r.get("grade", "")).lower())
    for k in st.get("skills") or []:
        if not k.get("name"):
            continue
        lv = k.get("level")
        lv = max(0, min(5, int(lv))) if isinstance(lv, (int, float)) else None
        conn.execute("INSERT INTO skills(name, level, branch_id) VALUES (?,?,?) ON CONFLICT(name) DO UPDATE SET "
                     "level=COALESCE(excluded.level, level), updated=CURRENT_TIMESTAMP",
                     (str(k["name"])[:80], lv, as_int(k.get("branch")) if exists(as_int(k.get("branch"))) else bid))
    return bid


def stream_turn(sid, text, hint, emit, model=None, qid=None, lesson=None):
    """A stream turn: rebuild memory, one fresh Claude call, file the turn under a branch."""
    conn = db()
    sess = conn.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone()
    uid = conn.execute("INSERT INTO messages(session_id, role, content) VALUES (?,?,?)",
                       (sid, "user", text)).lastrowid
    asking = conn.execute("SELECT * FROM questions WHERE id=? AND session_id=?", (qid, sid)).fetchone() if qid else None
    if asking:
        conn.execute("UPDATE questions SET status='asked', msg_id=?, updated=CURRENT_TIMESTAMP WHERE id=?", (uid, qid))
    if lesson and conn.execute("SELECT 1 FROM lessons WHERE id=? AND session_id=? AND status='planned'", (lesson, sid)).fetchone():
        conn.execute("UPDATE lessons SET status='done' WHERE session_id=? AND status='active'", (sid,))
        conn.execute("UPDATE lessons SET status='active', step=0, updated=CURRENT_TIMESTAMP WHERE id=?", (lesson,))
        plan = json.loads(conn.execute("SELECT plan FROM lessons WHERE id=?", (lesson,)).fetchone()[0])
        for q in {q for st in plan["steps"] for q in st["questions"]}:   # the lesson takes these questions on
            conn.execute("UPDATE questions SET status='asked', updated=CURRENT_TIMESTAMP WHERE id=? AND status='open'", (q,))
    conn.commit()
    ctx, loaded, cur = build_context(conn, sid, text, hint, asking)
    prompt = ctx + "\n\n" + with_shell_context(conn, sid, text)
    try:
        parts, cost = stream_claude(sess, prompt, emit, model)
    except RuntimeError as e:
        conn.execute("INSERT INTO messages(session_id, role, content, branch_id) VALUES (?,?,?,?)",
                     (sid, "error", str(e), current_branch(conn, sid)))
        conn.commit()
        record(sid, "error")
        return emit({"t": "error", "error": str(e)})
    st, rows = {}, []
    for kind, val in parts:
        if kind == "tool":
            rows.append(("tool", json.dumps({k: val[k] for k in ("name", "input", "output")})))
            continue
        t, s = split_state(val)
        st = json.loads(s) if s else st
        if t:
            rows.append(("assistant", t))
    fallback = (asking and asking["new_branch"]) or " ".join(text.split()[:8])
    if hint == "new" and not (isinstance(st.get("branch"), dict) and st["branch"].get("new")):
        st["branch"] = {"new": fallback, "parent": cur}   # the learner asked for a new branch
    bid = apply_state(conn, sid, st, cur, fallback=fallback)
    conn.execute("UPDATE messages SET branch_id=?, meta=? WHERE id=?",
                 (bid, json.dumps({"loaded": loaded, "hint": hint}), uid))
    conn.execute("UPDATE messages SET branch_id=? WHERE session_id=? AND branch_id IS NULL AND role='shell'", (bid, sid))
    for i, (r, content) in enumerate(rows):
        conn.execute("INSERT INTO messages(session_id, role, content, cost, branch_id) VALUES (?,?,?,?,?)",
                     (sid, r, content, cost if i == len(rows) - 1 else None, bid))
    conn.execute("UPDATE sessions SET state=?, updated=CURRENT_TIMESTAMP WHERE id=?", (json.dumps(st) if st else sess["state"], sid))
    conn.commit()
    emit({"t": "done", "branch": bid})
    record(sid, "turn")
    threading.Thread(target=librarian, args=(bid,), daemon=True).start()


def export_turn(sid, sess, prompt, emit):
    """The stream's "Export to vault": a one-off call that writes topic notes from the branch notes."""
    conn = db()
    try:
        parts, cost = stream_claude(sess, prompt, emit)
    except RuntimeError as e:
        conn.execute("INSERT INTO messages(session_id, role, content) VALUES (?,?,?)", (sid, "error", str(e)))
        conn.commit()
        return emit({"t": "error", "error": str(e)})
    text = "\n\n".join(split_state(v)[0] for k, v in parts if k == "text").strip()
    conn.execute("INSERT INTO messages(session_id, role, content, cost) VALUES (?,?,?,?)",
                 (sid, "export", text or "(done)", cost))
    conn.commit()
    emit({"t": "done"})
    record(sid, "export")


def quick_json(prompt, schema, system, model="haiku", timeout=180):
    """A small structured call with no tools, MCP servers or skills (a few hundred tokens of overhead)."""
    p = subprocess.run(["claude", "-p", prompt, "--model", model, "--tools", "", "--no-session-persistence",
                        "--strict-mcp-config", "--disable-slash-commands", "--system-prompt", system,
                        "--output-format", "json", "--json-schema", json.dumps(schema)],
                       cwd=APP, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
    d = json.loads(p.stdout)
    if d.get("is_error") or not isinstance(d.get("structured_output"), dict):
        raise RuntimeError(d.get("result") or p.stderr or "no structured output")
    return d["structured_output"]


Q_SCHEMA = {"type": "object", "required": ["title", "question", "context", "branch", "new_branch", "related", "concepts"],
            "properties": {"title": {"type": "string"}, "question": {"type": "string"}, "context": {"type": "string"},
                           "branch": {"type": ["integer", "null"]}, "new_branch": {"type": "string"},
                           "related": {"type": "array", "items": {"type": "integer"}},
                           "concepts": {"type": "array", "items": {"type": "string"}}}}
FILER = ("You file a learner's quick question for a Socratic tutoring app. The learner jotted it down mid-study to ask "
         "later. Do NOT answer it and give no hints. title: 3-8 words. question: the question rewritten so it stands on "
         "its own months from now: complete and precise, shorthand and pronouns expanded using the branches and recent "
         "conversation; keep the learner's intent, voice and scope (don't broaden it or add sub-questions). context: 1-2 "
         "sentences for the tutor: what the learner seems to be getting at, which earlier conclusion it builds on or "
         "challenges, what to check they know first. branch: id of the ONE existing branch whose topic it is, or null if "
         "none is: a question about a different concept gets a new branch even when an existing one sparked it (then "
         "list that one in related). new_branch: if branch is null, a short concrete title for a new branch, else empty. related: other "
         "branch ids it touches, max 3. concepts: 1-3 skill names it involves, reusing existing names exactly when they fit.")


LESSON_SCHEMA = {"type": "object", "required": ["title", "goal", "minutes", "steps", "left_out"], "properties": {
    "title": {"type": "string"}, "goal": {"type": "string"}, "minutes": {"type": "integer"},
    "steps": {"type": "array", "items": {"type": "object", "required": ["title", "goal", "questions", "check", "activity"],
              "properties": {"title": {"type": "string"}, "goal": {"type": "string"},
                             "questions": {"type": "array", "items": {"type": "integer"}},
                             "check": {"type": "string"}, "activity": {"type": "string"}}}},
    "left_out": {"type": "array", "items": {"type": "object", "required": ["id", "why"],
                 "properties": {"id": {"type": "integer"}, "why": {"type": "string"}}}}}}
PLANNER = ("You design a short Socratic lesson for one learner, built from questions they jotted down while studying. "
           "Their questions are the syllabus: they show exactly where their curiosity and gaps are. Pick a coherent "
           "set of questions (one sitting, 20-45 minutes; put the rest in left_out with a one-line reason, e.g. a "
           "different topic or needs another lesson first). Order steps so prerequisites come first, and group questions "
           "that share an underlying idea. Use the branch notes: skip what the learner already showed they understand, "
           "and aim at misconceptions they had. Each step: title; goal (what they should be able to explain or do "
           "after it); questions (ids it answers; a step may answer none if it builds a needed prerequisite); check "
           "(the opening question that diagnoses what they already think, asked before any teaching); activity (a "
           "hands-on exercise, ideally code they predict then run, or a whiteboard sketch). 2-6 steps. title: what the "
           "lesson is about, 3-8 words. goal: one sentence. Write for the tutor, tersely. Never answer the questions.")


def plan_lesson(conn, sid, ids=None):
    qs = conn.execute("SELECT * FROM questions WHERE session_id=? AND status='open' ORDER BY id", (sid,)).fetchall()
    if ids:
        qs = [q for q in qs if q["id"] in ids]
    if not qs:
        raise RuntimeError("no open questions to plan from")
    near = {q["branch_id"] for q in qs} | {i for q in qs for i in json.loads(q["related"] or "[]")}
    blocks = [branch_block(b) for b in conn.execute("SELECT * FROM branches WHERE session_id=? ORDER BY updated DESC", (sid,))
              if b["id"] in near]
    skills = conn.execute("SELECT name, level FROM skills ORDER BY updated DESC LIMIT 60").fetchall()
    prompt = ("## The learner's open questions\n" + "\n".join(
                f"- Q{q['id']} [{'#' + str(q['branch_id']) if q['branch_id'] else 'new topic: ' + (q['new_branch'] or '?')}] "
                f"{q['question'] or q['text']}" + (f" (note: {q['context']})" if q["context"] else "") for q in qs) +
              "\n\n## Branches these questions touch\n" + ("\n".join(blocks) or "(none)") +
              "\n\n## Skill levels (0-5)\n" + "\n".join(f"- {k['name']}: {'?' if k['level'] is None else k['level']}" for k in skills))
    r = quick_json(prompt, LESSON_SCHEMA, PLANNER, model="sonnet", timeout=240)
    valid = {q["id"] for q in qs}
    for st in r["steps"]:
        st["questions"] = [i for i in st["questions"] if i in valid]
    r["left_out"] = [x for x in r["left_out"] if x["id"] in valid]
    conn.execute("DELETE FROM lessons WHERE session_id=? AND status='planned'", (sid,))   # one draft at a time
    lid = conn.execute("INSERT INTO lessons(session_id, title, plan) VALUES (?,?,?)",
                       (sid, r["title"][:120], json.dumps(r))).lastrowid
    conn.commit()
    return lesson_dict(conn.execute("SELECT * FROM lessons WHERE id=?", (lid,)).fetchone())


def lesson_dict(l):
    return l and dict(l) | {"plan": json.loads(l["plan"])}


def lesson_block(conn, l):
    """The active lesson, for the tutor's memory."""
    p = json.loads(l["plan"])
    qt = {q["id"]: q for q in conn.execute("SELECT * FROM questions WHERE session_id=?", (l["session_id"],))}
    out = [f"## Active lesson #{l['id']}: {l['title']} (you are on step {l['step'] + 1} of {len(p['steps'])})",
           f"Goal: {p['goal']}",
           "Teach it as planned, Socratically: start each step with its check question and adapt to the answer (skip "
           "a step the learner already owns, slow down where they struggle). The learner may still ask anything; "
           "follow them, then steer back. Report progress with `lesson` in the state block."]
    for i, st in enumerate(p["steps"]):
        mark = "done" if i < l["step"] else "NOW" if i == l["step"] else "next"
        out.append(f"{i + 1}. [{mark}] {st['title']}: {st['goal']}")
        if i >= l["step"]:
            for qid in st["questions"]:
                if qid in qt:
                    out.append(f"   - answers Q{qid}: {qt[qid]['question'] or qt[qid]['text']}")
            out.append(f"   - check first: {st['check']}")
            out.append(f"   - activity: {st['activity']}")
    return out + [""]


def file_question(qid):
    """Background: enrich a jotted question and classify it into the branch tree."""
    conn = db()
    q = conn.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    sid = q["session_id"]
    branches = conn.execute("SELECT * FROM branches WHERE session_id=? ORDER BY updated DESC LIMIT 80", (sid,)).fetchall()
    titles = {b["id"]: b["title"] for b in branches}
    lines = []
    for b in branches:
        n = branch_dict(b)["notes"]
        lines.append(f"#{b['id']} {b['title']} [{b['status']}]" + (f" (split from #{b['parent_id']})" if b["parent_id"] else "")
                     + (f": {b['left_off']}" if b["left_off"] else "")
                     + "".join(f"\n    - {x}" for x in (n.get("insights") or [])[:3]))
    skills = [r[0] for r in conn.execute("SELECT name FROM skills ORDER BY updated DESC LIMIT 60")]
    recent = conn.execute("SELECT * FROM messages WHERE session_id=? AND role IN ('user','assistant') AND created <= ? "
                          "ORDER BY id DESC LIMIT 4", (sid, q["created"])).fetchall()
    prompt = ("## Branches\n" + ("\n".join(lines) or "(none yet)") +
              "\n\n## Existing skills\n" + (", ".join(skills) or "(none)") +
              "\n\n## What the learner was looking at when they jotted it (oldest first)\n" +
              "\n".join(msg_line(m, titles) for m in reversed(recent)) +
              f"\n\n## The jotted question\n{q['text']}")
    try:
        r = quick_json(prompt, Q_SCHEMA, FILER, model="sonnet")
        bid = r["branch"] if r["branch"] in titles else None
        conn.execute("UPDATE questions SET title=?, question=?, context=?, branch_id=?, new_branch=?, related=?, concepts=?, "
                     "status='open', updated=CURRENT_TIMESTAMP WHERE id=? AND status='filing'",
                     (r["title"][:100], r["question"], r["context"], bid, None if bid else (r["new_branch"] or r["title"])[:120],
                      json.dumps([i for i in r["related"] if i in titles and i != bid][:3]), json.dumps(r["concepts"][:3]), qid))
    except (RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError, KeyError, TypeError) as e:
        print(f"filing question {qid} failed: {e}", file=sys.stderr)
        conn.execute("UPDATE questions SET title=?, question=text, status='open' WHERE id=? AND status='filing'",
                     (" ".join(q["text"].split()[:8]), qid))
    conn.commit()
    record(sid, f"filed question {qid}")


TERM_KINDS = ["concept", "command", "function", "constant", "flag", "file", "reference", "note"]
TERM_ITEM = {"type": "object", "required": ["term", "kind", "definition", "example"],
             "properties": {"term": {"type": "string"}, "kind": {"type": "string", "enum": TERM_KINDS},
                            "definition": {"type": "string"}, "example": {"type": "string"}}}
NOTE_SCHEMA = {"type": "object", "required": ["summary", "left_off", "insights", "open_questions", "misconceptions", "terms"],
               "properties": {"terms": {"type": "array", "items": TERM_ITEM},
                              "summary": {"type": "string"}, "left_off": {"type": "string"},
                              "insights": {"type": "array", "items": {"type": "string"}},
                              "open_questions": {"type": "array", "items": {"type": "string"}},
                              "misconceptions": {"type": "array", "items": {"type": "string"}}}}
LIBRARIAN = ("You keep the memory of a Socratic tutoring app. A branch is one topic thread in a learner's "
             "continuous conversation. Update the branch's notes from its new exchanges. summary: 2-4 sentences "
             "on what the branch covered and concluded. left_off: one line, the exact point to resume from "
             "(the pending question or next step). insights: what the LEARNER demonstrated they understand "
             "(not what the tutor said), max 8, keep earlier ones that still hold. open_questions: questions "
             "raised and not yet settled, max 6. misconceptions: mistakes the learner made and corrected, max 6. "
             "terms: up to 5 specific terms from the NEW exchanges worth keeping in the learner's glossary: named "
             "concepts (L1D cache line size), commands (getconf), functions and APIs (sysconf), constants "
             "(_SC_LEVEL1_DCACHE_SIZE), flags (-fsanitize=alignment), files that matter, references worth looking up (man 3 "
             "sysconf, a spec section, a doc URL that was cited). Skip generic words and anything "
             "in the learner's glossary already; none is fine. definition: one plain sentence, as it applies here; "
             "example: a short usage (a command line, a call, a value), or empty. "
             "Be concrete (names, numbers, code). Reply only with the JSON.")


def librarian(bid):
    """Background: fold a branch's new messages into its notes, then mirror it to the vault."""
    with librarian_lock:
        try:
            conn = db()
            b = conn.execute("SELECT * FROM branches WHERE id=?", (bid,)).fetchone()
            new = conn.execute("SELECT * FROM messages WHERE branch_id=? AND id>? AND role IN ('user','assistant','shell') "
                               "ORDER BY id", (bid, b["upto"])).fetchall()
            if not new:
                return
            lines = []
            for m in new:
                if m["role"] == "shell":
                    r = json.loads(m["content"])
                    lines.append(f"learner ran ({r.get('lang', 'sh')}): {clip(r.get('src') or r['cmd'], 600)}\n"
                                 f"output (exit {r['code']}): {clip(r['output'], 600)}")
                else:
                    lines.append(f"{'learner' if m['role'] == 'user' else 'tutor'}: {clip(m['content'], 3000)}")
            known = [r[0] for r in conn.execute("SELECT term FROM terms WHERE session_id=? AND status != 'dismissed' "
                                                "ORDER BY id DESC LIMIT 150", (b["session_id"],))]
            prompt = (f"Branch #{bid}: {b['title']}\n\nLearner's glossary already: {', '.join(known) or '(empty)'}\n\nCurrent notes:\n"
                      + json.dumps({"summary": b["summary"], "left_off": b["left_off"]} | branch_dict(b)["notes"], indent=1)
                      + "\n\nNew exchanges:\n\n" + "\n\n".join(lines))
            n = quick_json(prompt, NOTE_SCHEMA, LIBRARIAN)
            conn.execute("UPDATE branches SET summary=?, left_off=?, notes=?, upto=? WHERE id=?",
                         (n["summary"], n["left_off"],
                          json.dumps({k: n[k] for k in ("insights", "open_questions", "misconceptions")}),
                          new[-1]["id"], bid))
            last = next((m["id"] for m in reversed(new) if m["role"] == "assistant"), new[-1]["id"])
            have = {t.lower() for t in known}
            for t in (n.get("terms") or [])[:5]:
                name = t["term"].strip()[:80]
                if name and name.lower() not in have:
                    have.add(name.lower())
                    conn.execute("INSERT INTO terms(session_id, term, kind, definition, example, branch_id, msg_id) "
                                 "VALUES (?,?,?,?,?,?,?)", (b["session_id"], name, t["kind"], t["definition"],
                                                            t["example"] or None, bid, last))
            if n["insights"] and b["due"] is None:   # something to remember now: first review tomorrow
                conn.execute("UPDATE branches SET stability=1, due=datetime('now', '+1 day') WHERE id=?", (bid,))
            conn.commit()
            write_branch_notes(conn)
            write_glossary(conn)
            write_index(conn)
            git_commit(f"stream: notes for branch #{bid} {b['title']}")
        except Exception as e:
            print(f"librarian failed for branch {bid}: {e}", flush=True)


DEFINER = ("You add one entry to a learner's glossary in a tutoring app. They selected some text in the conversation. "
           "term: the term itself, cleaned up (fix casing, drop stray punctuation; for a long selection, a 2-6 word "
           "name for the idea). kind: what it is (note = a fact or idea worth keeping rather than a term). definition: "
           "one or two plain sentences, as the term is used in this conversation, correct and specific. example: a short "
           "usage (command line, call, value) or empty.")


def define_term(tid):
    """Background: define a term the learner picked, in the context of the message it came from."""
    conn = db()
    t = conn.execute("SELECT * FROM terms WHERE id=?", (tid,)).fetchone()
    m = conn.execute("SELECT * FROM messages WHERE id=?", (t["msg_id"],)).fetchone() if t["msg_id"] else None
    b = conn.execute("SELECT * FROM branches WHERE id=?", (t["branch_id"],)).fetchone() if t["branch_id"] else None
    prompt = ((f"Topic: {b['title']}\n\n" if b else "") + (f"The message it came from:\n{clip(m['content'], 4000)}\n\n" if m else "")
              + f"Selected text: {t['term']}")
    try:
        r = quick_json(prompt, TERM_ITEM, DEFINER)
        conn.execute("UPDATE terms SET term=?, kind=?, definition=?, example=?, status='saved' WHERE id=?",
                     (r["term"].strip()[:80] or t["term"][:80], r["kind"], r["definition"], r["example"] or None, tid))
    except (RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError, KeyError) as e:
        print(f"defining term {tid} failed: {e}", file=sys.stderr)
        conn.execute("UPDATE terms SET status='saved' WHERE id=?", (tid,))
    conn.commit()
    write_glossary(conn)
    git_commit(f"glossary: {t['term'][:40]}")


def write_glossary(conn):
    """vault/Glossary.md: the saved terms, by branch, linked to the branch notes. Generated; do not edit."""
    rows = conn.execute("SELECT t.*, b.title AS btitle, b.id AS bid FROM terms t LEFT JOIN branches b ON b.id=t.branch_id "
                        "WHERE t.status='saved' ORDER BY b.id IS NULL, b.id, lower(t.term)").fetchall()
    out = ["---\ntags: [glossary]\n---\n", "# Glossary", "",
           "Terms kept while learning, generated by tutor/server.py from the stream; do not edit.", ""]
    group = object()
    for r in rows:
        if r["bid"] != group:
            group = r["bid"]
            out += ["", f"## [[Branches/{note_name({'id': r['bid'], 'title': r['btitle']})}|{r['btitle']}]]" if r["bid"] else "## Other", ""]
        line = f"- **{r['term']}**" + (f" ({r['kind']})" if r["kind"] and r["kind"] != "concept" else "")
        line += f": {r['definition']}" if r["definition"] else ""
        if r["example"]:
            line += f" `{r['example'].replace('`', '')}`"
        out.append(line)
    p = VAULT / "Glossary.md"
    text = "\n".join(out) + "\n"
    if not p.exists() or p.read_text() != text:
        p.write_text(text)


def note_name(b):
    return f"{b['id']} " + re.sub(r'[\\/:*?"<>|#^\[\]]', "", b["title"]).strip()[:80]


def write_branch_notes(conn):
    """vault/Branches/<id> <title>.md for every branch: generated from SQLite, do not edit."""
    BRANCHES.mkdir(parents=True, exist_ok=True)
    rows = {b["id"]: b for b in conn.execute("SELECT * FROM branches")}
    keep = set()
    for b in rows.values():
        n = branch_dict(b)["notes"]
        link = lambda i: f"[[Branches/{note_name(rows[i])}|{rows[i]['title']}]]" if i in rows else f"#{i}"
        out = ["---", "tags: [branch]", f"status: {b['status']}", f"created: {b['created']}", "---", "",
               f"# {b['title']}", "", "_Generated from the tutor's memory; edits here are overwritten._", ""]
        if b["parent_id"]:
            out += [f"Split from {link(b['parent_id'])}.", ""]
        out += [b["summary"] or "_No summary yet._", ""]
        if b["left_off"]:
            out += [f"**Where we left off:** {b['left_off']}", ""]
        for key, label in (("insights", "What I can explain"), ("misconceptions", "Misconceptions corrected"),
                           ("open_questions", "Open questions")):
            if n.get(key):
                out += [f"## {label}", ""] + [f"- {x}" for x in n[key]] + [""]
        kids = [i for i, c in rows.items() if c["parent_id"] == b["id"]]
        lk = conn.execute("SELECT * FROM links WHERE a=? OR b=?", (b["id"], b["id"])).fetchall()
        if kids or lk:
            out += ["## Connections", ""] + [f"- branch: {link(i)}" for i in kids]
            out += [f"- {l['kind']}: {link(l['b'] if l['a'] == b['id'] else l['a'])}" + (f" ({l['note']})" if l["note"] else "")
                    for l in lk]
            out.append("")
        sk = conn.execute("SELECT name, level FROM skills WHERE branch_id=?", (b["id"],)).fetchall()
        if sk:
            out += ["## Skills", ""] + [f"- {r['name']}: {'?' if r['level'] is None else r['level']}/5" for r in sk] + [""]
        p = BRANCHES / f"{note_name(b)}.md"
        keep.add(p.name)
        text = "\n".join(out)
        if not p.exists() or p.read_text() != text:
            p.write_text(text)
    for p in BRANCHES.glob("*.md"):   # renamed branches leave their old note behind
        if p.name not in keep:
            p.unlink()


def recall(bid):
    conn = db()
    b = conn.execute("SELECT * FROM branches WHERE id=?", (bid,)).fetchone()
    if not b:
        raise SystemExit(f"no branch #{bid}")
    print(branch_block(b))
    kids = conn.execute("SELECT * FROM branches WHERE parent_id=?", (bid,)).fetchall()
    for l in conn.execute("SELECT * FROM links WHERE a=? OR b=?", (bid, bid)):
        print(f"link: {l['kind']} #{l['a']} -> #{l['b']}")
    for k in kids:
        print(f"sub-branch: {branch_block(k, full=False)[2:]}")
    print("\n## Exchanges")
    total = 0
    for m in conn.execute("SELECT * FROM messages WHERE branch_id=? AND role IN ('user','assistant','shell') ORDER BY id", (bid,)):
        if m["role"] == "shell":
            r = json.loads(m["content"])
            line = f"learner ran: {clip(r.get('src') or r['cmd'], 400)} -> exit {r['code']}: {clip(r['output'], 400)}"
        else:
            line = f"{'learner' if m['role'] == 'user' else 'tutor'} ({m['created'][:16]}): {clip(m['content'], 2500)}"
        total += len(line)
        if total > 40000:
            print("… (truncated; the rest is in the stream's TRANSCRIPT.md)")
            break
        print(line + "\n")


def move_turn(conn, sid, msg_id, target):
    """Refile a learner message and the replies up to the next learner message."""
    if isinstance(target, str) and target.startswith("new:"):
        src = conn.execute("SELECT branch_id FROM messages WHERE id=?", (msg_id,)).fetchone()
        target = conn.execute("INSERT INTO branches(session_id, title, parent_id) VALUES (?,?,?)",
                              (sid, target[4:].strip()[:120] or "Untitled", src and src[0])).lastrowid
    elif not conn.execute("SELECT 1 FROM branches WHERE id=? AND session_id=?", (as_int(target), sid)).fetchone():
        raise ValueError("no such branch")
    nxt = conn.execute("SELECT MIN(id) FROM messages WHERE session_id=? AND role='user' AND id>?", (sid, msg_id)).fetchone()[0]
    conn.execute("UPDATE messages SET branch_id=? WHERE session_id=? AND id>=? AND id<?",
                 (as_int(target), sid, msg_id, nxt or 1 << 62))
    conn.commit()
    return as_int(target)


SPLIT_SCHEMA = {"type": "object", "required": ["branches", "skills"], "properties": {
    "branches": {"type": "array", "items": {"type": "object",
        "required": ["key", "title", "parent", "turns", "status"] + NOTE_SCHEMA["required"],
        "properties": {"key": {"type": "string"}, "title": {"type": "string"},
                       "parent": {"type": ["string", "null"]},
                       "turns": {"type": "array", "items": {"type": "integer"}},
                       "status": {"type": "string", "enum": ["open", "paused", "resolved"]}} | NOTE_SCHEMA["properties"]}},
    "links": {"type": "array", "items": {"type": "object", "required": ["from", "to", "kind"], "properties": {
        "from": {"type": "string"}, "to": {"type": "string"},
        "kind": {"type": "string", "enum": ["relates", "prereq", "contrasts", "example"]}}}},
    "skills": {"type": "array", "items": {"type": "object", "required": ["name", "key"], "properties": {
        "name": {"type": "string"}, "level": {"type": ["integer", "null"]}, "key": {"type": "string"}}}}}}


def import_session(old_sid):
    """Copy an old session into the stream, split into branches by one Claude call."""
    conn = db()
    stream = ensure_stream(conn)
    old = conn.execute("SELECT * FROM sessions WHERE id=?", (old_sid,)).fetchone()
    if not old or old["kind"] == "stream":
        raise SystemExit("no such (non-stream) session")
    msgs = conn.execute("SELECT * FROM messages WHERE session_id=? ORDER BY id", (old_sid,)).fetchall()
    users = [m for m in msgs if m["role"] == "user"]
    if not users:
        raise SystemExit("nothing to import")
    convo, n = [], -1
    for m in msgs:
        if m["role"] == "user":
            n += 1
            convo.append(f"=== turn {n} ===\nlearner: {clip(m['content'], 1500)}")
        elif m["role"] == "assistant":
            convo.append(f"tutor: {clip(m['content'], 2000)}")
    prompt = (f"Session \"{old['title']}\". Skill map at the end: {old['state'] or 'none'}\n\n"
              "Split this tutoring conversation into topic branches: a new branch wherever the learner pivoted "
              "to a different question or concept; sub-topics get a parent. Every turn number belongs to exactly "
              "one branch. Prefer 3-10 branches with short concrete titles. Give each branch its notes (summary, "
              "left_off, insights the learner demonstrated, open_questions, misconceptions), links between "
              "branches, and map each skill-map skill to the branch it belongs to (keep its level).\n\n"
              + "\n\n".join(convo))
    print(f"splitting {len(users)} turns with Claude…", flush=True)
    res = quick_json(prompt, SPLIT_SCHEMA, "You organize tutoring transcripts. " + LIBRARIAN.split(". ", 1)[1],
                     model="sonnet", timeout=600)
    ids, of_turn = {}, {}
    for b in res["branches"]:
        ids[b["key"]] = conn.execute(
            "INSERT INTO branches(session_id, title, status, summary, left_off, notes, created) VALUES (?,?,?,?,?,?,?)",
            (stream["id"], b["title"][:120], b["status"],
             b["summary"] + f" (Imported from session \"{old['title']}\"; code in {old['workspace']}.)", b["left_off"],
             json.dumps({k: b[k] for k in ("insights", "open_questions", "misconceptions")}), old["created"])).lastrowid
        for t in b["turns"]:
            of_turn[t] = ids[b["key"]]
    for b in res["branches"]:
        if b.get("parent") in ids and ids[b["parent"]] != ids[b["key"]]:
            conn.execute("UPDATE branches SET parent_id=? WHERE id=?", (ids[b["parent"]], ids[b["key"]]))
    for l in res.get("links") or []:
        if l["from"] in ids and l["to"] in ids and l["from"] != l["to"]:
            conn.execute("INSERT OR IGNORE INTO links(a, b, kind) VALUES (?,?,?)", (ids[l["from"]], ids[l["to"]], l["kind"]))
    for k in res["skills"]:
        if k["key"] in ids:
            conn.execute("INSERT OR REPLACE INTO skills(name, level, branch_id) VALUES (?,?,?)",
                         (k["name"][:80], k.get("level"), ids[k["key"]]))
    first = next(iter(ids.values()))
    n, bid, last = -1, first, 0
    for m in msgs:
        if m["role"] == "user":
            n += 1
            bid = of_turn.get(n, bid)
        last = conn.execute("INSERT INTO messages(session_id, role, content, cost, created, branch_id) VALUES (?,?,?,?,?,?)",
                            (stream["id"], m["role"], m["content"], m["cost"], m["created"], bid)).lastrowid
    conn.execute("UPDATE branches SET upto=?, updated=CURRENT_TIMESTAMP WHERE session_id=?", (last, stream["id"]))
    # what the learner already showed goes on the review schedule, first review tomorrow
    conn.execute("UPDATE branches SET stability=1, due=datetime('now', '+1 day') WHERE session_id=? AND due IS NULL "
                 "AND json_array_length(json_extract(notes, '$.insights')) > 0", (stream["id"],))
    conn.commit()
    write_branch_notes(conn)
    record(stream["id"], f"import session {old['title']}")
    print(f"imported {len(msgs)} messages into {len(ids)} branches:")
    for b in res["branches"]:
        print(f"  #{ids[b['key']]} {b['title']} ({len(b['turns'])} turns, {b['status']})")


def stream_export_prompt(workspace):
    return f"""Update the Obsidian vault at {ROOT}/vault from the stream (pause tutoring for this turn).

The tutor's memory already mirrors every branch to `vault/Branches/` (generated; do not edit those).
For each core concept the learner has worked on (see the branch notes and the skill map), create or
update `{ROOT}/vault/Topics/<Concept>.md`: a short evergreen note in your own words, with frontmatter
`summary: <one line, under 120 chars>` (it feeds vault/INDEX.md), what the learner can now explain,
misconceptions corrected, and [[wikilinks]] to the branch notes it draws on. Check vault/INDEX.md for
existing topics first. Merge into existing notes instead of duplicating, and keep what is there.
Make sure `{workspace}/RUN.md` is complete.

Reply with only the list of files you wrote. Do not include a state block."""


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
            ensure_stream(conn)
            rows = conn.execute("SELECT id, title, state, updated, kind FROM sessions "
                                "ORDER BY kind='stream' DESC, updated DESC")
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
        if len(parts) == 4 and parts[:2] == ["api", "sessions"] and parts[3] == "questions":
            return self.send(200, [dict(q) for q in conn.execute(
                "SELECT * FROM questions WHERE session_id=? AND status != 'dismissed' ORDER BY id DESC", (int(parts[2]),))])
        if len(parts) == 4 and parts[:2] == ["api", "sessions"] and parts[3] == "terms":
            return self.send(200, [dict(t) for t in conn.execute(
                "SELECT * FROM terms WHERE session_id=? AND status != 'dismissed' ORDER BY id", (int(parts[2]),))])
        if len(parts) == 3 and parts[:2] == ["api", "sessions"]:
            sid = int(parts[2])
            sess = conn.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone()
            if not sess:
                return self.send(404, {"error": "no such session"})
            msgs = conn.execute("SELECT id, role, content, cost, created, branch_id, meta FROM messages "
                                "WHERE session_id=? ORDER BY id", (sid,))
            cost = conn.execute("SELECT SUM(cost) FROM messages WHERE session_id=?", (sid,)).fetchone()[0]
            out = dict(sess) | {"busy": sid in busy, "cost": cost or 0, "messages": [dict(m) for m in msgs]}
            if sess["kind"] == "stream":
                out["branches"] = [branch_dict(b) for b in conn.execute(
                    "SELECT * FROM branches WHERE session_id=? ORDER BY updated DESC", (sid,))]
                out["links"] = [dict(l) for l in conn.execute(
                    "SELECT l.* FROM links l JOIN branches b ON b.id=l.a WHERE b.session_id=?", (sid,))]
                out["skills"] = [dict(k) for k in conn.execute("SELECT * FROM skills ORDER BY name")]
                out["now"] = conn.execute("SELECT datetime('now')").fetchone()[0]
                out["lesson"] = lesson_dict(conn.execute(
                    "SELECT * FROM lessons WHERE session_id=? AND status IN ('active','planned') "
                    "ORDER BY status='active' DESC, id DESC LIMIT 1", (sid,)).fetchone())
                out["terms"] = [dict(t) for t in conn.execute(
                    "SELECT * FROM terms WHERE session_id=? AND status != 'dismissed' ORDER BY id", (sid,))]
                out["questions"] = [dict(q) for q in conn.execute(
                    "SELECT * FROM questions WHERE session_id=? AND status != 'dismissed' ORDER BY id DESC", (sid,))]
                r = conn.execute("SELECT COUNT(*), SUM(grade != 'again'), SUM(was_due), SUM(was_due AND grade != 'again') "
                                 "FROM reviews r JOIN branches b ON b.id=r.branch_id "
                                 "WHERE b.session_id=? AND r.at > datetime('now', '-30 days')", (sid,)).fetchone()
                out["review_stats"] = {"n": r[0], "ok": r[1] or 0, "due_n": r[2] or 0, "due_ok": r[3] or 0}
            return self.send(200, out)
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
                model = body.get("model") if body.get("model") in MODELS else None
                if sess["kind"] == "stream":
                    hint = body.get("branch")
                    hint = "new" if hint == "new" else as_int(hint)
                    qid, lesson = as_int(body.get("question")), as_int(body.get("lesson"))
                    return self.stream(sid, lambda emit: stream_turn(sid, text, hint, emit, model, qid, lesson))
                prompt = with_shell_context(conn, sid, text)
                return self.stream(sid, lambda emit: turn(sid, "assistant", prompt, text, emit, model))
            if parts[3] == "move" and sess["kind"] == "stream":
                body = self.body()
                try:
                    bid = move_turn(conn, sid, int(body["msg"]), body["branch"])
                except (KeyError, ValueError) as e:
                    return self.send(400, {"error": str(e)})
                write_branch_notes(conn)
                record(sid, f"moved a turn to branch #{bid}")
                threading.Thread(target=librarian, args=(bid,), daemon=True).start()
                return self.send(200, {"branch": bid})
            if parts[3] == "questions" and sess["kind"] == "stream":
                body = self.body()
                if body.get("op") in ("dismiss", "reopen", "answered"):
                    st = {"dismiss": "dismissed", "reopen": "open", "answered": "answered"}[body["op"]]
                    conn.execute("UPDATE questions SET status=?, updated=CURRENT_TIMESTAMP WHERE id=? AND session_id=?",
                                 (st, as_int(body.get("id")), sid))
                    conn.commit()
                    return self.send(200, {"ok": True})
                text = (body.get("text") or "").strip()
                if not text:
                    return self.send(400, {"error": "empty question"})
                qid = conn.execute("INSERT INTO questions(session_id, text) VALUES (?,?)", (sid, text[:4000])).lastrowid
                conn.commit()
                threading.Thread(target=file_question, args=(qid,), daemon=True).start()
                return self.send(200, {"id": qid})
            if parts[3] == "terms" and sess["kind"] == "stream":
                body = self.body()
                op, tid = body.get("op"), as_int(body.get("id"))
                if op in ("keep", "dismiss", "delete"):
                    conn.execute("UPDATE terms SET status=? WHERE id=? AND session_id=?",
                                 ({"keep": "saved", "dismiss": "dismissed", "delete": "dismissed"}[op], tid, sid))
                    conn.commit()
                    write_glossary(conn)
                    return self.send(200, {"ok": True})
                if op == "add":
                    text = " ".join((body.get("text") or "").split())[:400]
                    if not text:
                        return self.send(400, {"error": "nothing selected"})
                    msg = as_int(body.get("msg"))
                    row = conn.execute("SELECT branch_id FROM messages WHERE id=? AND session_id=?", (msg, sid)).fetchone()
                    tid = conn.execute("INSERT INTO terms(session_id, term, branch_id, msg_id, status) VALUES (?,?,?,?, 'defining')",
                                       (sid, text, row["branch_id"] if row else current_branch(conn, sid), msg if row else None)).lastrowid
                    conn.commit()
                    threading.Thread(target=define_term, args=(tid,), daemon=True).start()
                    return self.send(200, {"id": tid})
                return self.send(400, {"error": "unknown terms op"})
            if parts[3] == "lesson" and sess["kind"] == "stream":
                body = self.body()
                if body.get("op") == "plan":
                    try:
                        ids = [as_int(i) for i in body.get("ids") or []]
                        l = plan_lesson(conn, sid, [i for i in ids if i] or None)
                    except (RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError, KeyError, TypeError) as e:
                        return self.send(500, {"error": f"planning failed: {e}"})
                    record(sid, f"planned lesson {l['id']}")
                    return self.send(200, l)
                if body.get("op") in ("end", "discard"):
                    conn.execute("UPDATE lessons SET status='done', updated=CURRENT_TIMESTAMP WHERE id=? AND session_id=?",
                                 (as_int(body.get("id")), sid))
                    conn.commit()
                    return self.send(200, {"ok": True})
                return self.send(400, {"error": "unknown lesson op"})
            if parts[3] == "review" and sess["kind"] == "stream":
                body = self.body()
                try:
                    if body.get("op") == "next":
                        return self.send(200, review_question(conn, sid, bool(body.get("early")), body.get("skip") or [])
                                         or {"done": True})
                    if body.get("op") == "check":
                        return self.send(200, review_feedback(body["question"], body.get("key", ""), body.get("answer", "")))
                    if body.get("op") == "grade":
                        bid = as_int(body.get("branch"))
                        review(conn, bid, body["grade"])
                        conn.execute("INSERT INTO messages(session_id, role, content, branch_id) VALUES (?,?,?,?)",
                                     (sid, "review", json.dumps({k: body.get(k) for k in
                                      ("question", "answer", "feedback", "grade", "suggested")}), bid))
                        conn.commit()
                        b = conn.execute("SELECT stability, due FROM branches WHERE id=?", (bid,)).fetchone()
                        record(sid, f"review #{bid}: {body['grade']}")
                        return self.send(200, {"stability": b["stability"], "due": b["due"]})
                except (RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError, KeyError) as e:
                    return self.send(500, {"error": f"review failed: {e}"})
                return self.send(400, {"error": "unknown review op"})
            if parts[3] == "branch" and sess["kind"] == "stream":
                body = self.body()
                bid = as_int(body.get("id"))
                if body.get("status") in ("open", "paused", "resolved"):
                    conn.execute("UPDATE branches SET status=? WHERE id=? AND session_id=?", (body["status"], bid, sid))
                if (body.get("title") or "").strip():
                    conn.execute("UPDATE branches SET title=? WHERE id=? AND session_id=?",
                                 (body["title"].strip()[:120], bid, sid))
                conn.commit()
                write_branch_notes(conn)
                record(sid, f"branch #{bid} {body.get('status') or 'renamed'}")
                return self.send(200, {"ok": True})
            if parts[3] == "board":
                save_board(sess, self.body())
                return self.send(200, {"ok": True})
            if parts[3] == "export":
                (VAULT / "Sessions").mkdir(parents=True, exist_ok=True)
                (VAULT / "Topics").mkdir(parents=True, exist_ok=True)
                if sess["kind"] == "stream":
                    prompt = stream_export_prompt(sess["workspace"])
                    sess = dict(sess) | {"kind": "export"}   # one-off call: no memory needed, no resume
                    return self.stream(sid, lambda emit: export_turn(sid, sess, prompt, emit))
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
                    choices=["serve", "register", "export-instructions", "adopt", "search", "index",
                             "recall", "import-session"])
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
    elif a.cmd == "recall":
        recall(int(a.dir[0].lstrip("#")))
    elif a.cmd == "import-session":
        import_session(int(a.dir[0]))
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
        ensure_stream(db()).keys()
        threading.Thread(target=autosave, daemon=True).start()
        print(f"tutor on http://{HOST}:{PORT}  (default cwd for Claude: {ROOT})", flush=True)
        ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
