# tutor

Self-hosted web UI for Socratic tutoring sessions (the `socratic-tutor` skill). Every
turn runs real Claude Code (`claude -p --resume`), so the tutor can read, compile and run
code. Python stdlib only.

```
~/dev/experiments/                 git repo; auto-committed + pushed after every change
  tutor/server.py   HTTP server + CLI      tutor/index.html  the UI
  tutor/prompt.md   web-specific rules     tutor/tutor.db    sessions + messages (SQLite, gitignored cache)
  sessions/<date>-<slug>/          one workspace per session: code, RUN.md, TRANSCRIPT.md, build/ (ignored)
  vault/                           Obsidian vault
    INDEX.md                       generated: one line per session/topic (agents read this first)
    Sessions/  Topics/  Backlog.md
    Workspaces -> ../sessions      symlink, so notes can [[link]] RUN.md / TRANSCRIPT.md
```

## Run

```sh
python3 ~/dev/experiments/tutor/server.py          # http://127.0.0.1:8377
```

From your laptop: `ssh -L 8377:localhost:8377 <this-box>`, then open http://localhost:8377.
It binds to localhost on purpose: the page has no auth, and anyone who can reach it can
make Claude Code run commands as you. Over Tailscale, use `TUTOR_HOST=<tailscale-ip>`.

| env | default | |
|---|---|---|
| `TUTOR_HOST` / `TUTOR_PORT` | `127.0.0.1` / `8377` | |
| `TUTOR_PERMISSION_MODE` | `auto` | passed to `claude --permission-mode` |
| `TUTOR_ADD_DIRS` | `~/dev` | `:`-separated extra dirs Claude may access |
| `TUTOR_GIT_PUSH` | `1` | push after each auto-commit (`0` = commit only) |
| `TUTOR_AUTOSAVE_SECS` | `300` | also commit + push notes edited directly in Obsidian |

**The stream** (home screen; design in `STREAM.md`): one lifelong conversation across every
topic. Just keep asking; the tutor files each turn under a **branch** (a topic thread), starts a
new branch when you pivot, pauses the one you left, and links related branches. Every turn is a
fresh `claude -p` call whose memory is rebuilt from SQLite (branch index, the current branch's
notes, up to 3 related branches, recent messages, the skill map); "tutor recalled: …" under your
message shows what it loaded, and the tutor can pull any branch with `server.py recall <id>`.
After each turn a cheap background call (Haiku, no tools) updates that branch's summary, "where
we left off", insights, open questions and corrected misconceptions, mirrored to
`vault/Branches/`. Click a branch chip to filter to that branch, continue it next, or move the turn;
the right panel is the branch tree (**Continue**, ✓ resolve) and the skills of the selected branch;
**⑂ New** forces a new branch. **Review** (Anki-style): branches you've shown understanding in are
scheduled; the Review dialog asks one recall question at a time, outside the stream, checks your
answer and suggests a grade you confirm (again / hard / good / easy, keys 1-4). **Graph** (G, or the
local graph at the top of the panel) is an Obsidian-style map: branches sized by turns and coloured
by the tree they grew from, the concepts learned in each, split / prerequisite / relates / contrasts
links, due and current rings; drag, zoom, search, Local mode with a depth, and a detail card per node
(Show in stream, Continue, Resolve). On phones the session list is behind ☰. **Quick questions**: press Q (or
**+ Question**) to jot down a question that pops into your head without leaving what you're doing.
A background call (Sonnet, about a cent) rewrites it to stand on its own, adds a note for the tutor
and files it under a branch (or a new topic); it appears in the panel and as a ◆ in the graph. The
tutor brings open questions up when the conversation makes them answerable, or **Ask** puts one in
the message box under its branch. **Plan a lesson** turns your open questions into a 2-6 step
lesson ordered by prerequisites and aimed at your gaps; **Start lesson** hands it to the tutor,
which follows it step by step in the stream (progress shows in the panel). **Terms**: after each turn the background notes call
suggests up to 5 specific terms worth keeping (concepts, commands, functions, constants, flags, files,
references) as chips under the reply; click one to keep it. Select any text in the chat for **+ Term**
(defined in the context it came from). **Terms** (T) is the searchable glossary, grouped by topic,
kind or A–Z, mirrored to `vault/Glossary.md` with links to the branch notes. Tutor turns run on **Sonnet** (`TUTOR_MODEL` changes it); the
**Opus** button sends just the next message with Opus. Turns load no MCP servers
(`--strict-mcp-config`): the tutor doesn't use your connectors. `server.py import-session <id>` copies an old session into the
stream, split into branches by one Claude call (done for "Data alignment & linebench"). Old
sessions still work as before under "Earlier sessions".

The sidebar shows plan usage (5-hour and 7-day windows) from the last Claude call.
**Whiteboard** (floating button, always visible; tap opens full screen, Esc or Done closes; hold
the button and drag it to the top to dock the board over the top half, with the chat underneath;
drag the grip under the board to resize, **Dock / Full screen** switches): your scratch pad. Dark paper with white ink by default (Dark/Light switch; colours adapt). Pressure-sensitive ink with smoothing and tapering (vendored
[perfect-freehand](https://github.com/steveruizok/perfect-freehand), MIT), highlighter, stroke
eraser, text, box, arrow, lined/grid/dot paper that grows as you write, zoom (pinch,
Ctrl+scroll, Ctrl+= / Ctrl+- / Ctrl+0, or the − % + buttons), undo/redo
(Ctrl+Z / Ctrl+Shift+Z), keys P H E T B A for tools. With a pen, fingers scroll and palms
don't ink; the pen always wins over a palm that landed first. **Lag slider** (0–120 ms, default 28,
double-click resets): how far the ink tip trails the pen. Above 0 the ink glides along the pen's exact path and
settles into it, trailing further on fast sweeps and barely at all on slow small writing (pen pressure is
smoothed and fast strokes come out slightly thinner, like a nib); 0 is *instant*: drawn at the pen with prediction. Low-latency ink: one opaque desynchronized canvas plus pen prediction; the status
line under the board says what your browser actually enabled (`localStorage['tutor-lowlatency'] = '0'`
turns the low-latency canvas off if a device misbehaves). Autosaved as `whiteboard.png` / `.json` in the workspace and committed with it.
Never sent to the tutor (images cost tokens every turn).
In a session, `!cmd` runs a command in the workspace. **Inline cells**: code blocks tagged
sh/bash, python, c, cpp, js, rust or go are editable in the chat; **Run** (or Ctrl+Enter) runs them in
place and shows the output under the block (**Reset** undoes your edits). **+ Code** adds a scratch cell
with a language picker. Non-shell cells are saved as `build/cells/cell-<id>.<ext>` in the workspace
(git-ignored) and compiled/run from the session directory. Every run, with your edited code, goes to the
tutor with your next message.

## Terminal sessions

The skill (`~/.claude/skills/socratic-tutor/SKILL.md`, "Persistence" section) tells every
Claude Code tutoring session to register itself:

```sh
python3 server.py register --title "..." --state '{"topic": ..., "skills": [...]}'
python3 server.py export-instructions --title "..."   # the vault note format
```

`register` imports the transcript and stores the session's cwd, so you can continue the
session in the browser. Close it in the terminal first: two `claude` processes writing to
the same session will fork it.

## Existing experiments, search

```sh
python3 server.py adopt some-old-experiment/ --title "..."   # moves it to sessions/, adds a session
python3 server.py search fork subreaper                      # compact: few short lines per file
python3 server.py index                                      # rebuild vault/INDEX.md
```

## Obsidian

Open `~/dev/experiments/vault` as a vault. "Export to vault" in the UI (or the
`export-instructions` flow in a terminal) writes `Sessions/<date> <title>.md` and creates or
updates `Topics/<Concept>.md`, linked with `[[wikilinks]]`. Re-exporting overwrites the
session note and merges the topic notes.
