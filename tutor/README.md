# tutor

Self-hosted web UI for Socratic tutoring sessions (the `socratic-tutor` skill). Every
turn runs real Claude Code (`claude -p --resume`), so the tutor can read, compile and run
code. Python stdlib only.

```
~/dev/experiments/
  tutor/server.py   HTTP server + CLI      tutor/index.html  the UI
  tutor/prompt.md   web-specific rules     tutor/tutor.db    sessions + messages (SQLite)
  vault/            Obsidian vault: Sessions/ (one note per session), Topics/ (evergreen notes)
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

## Obsidian

Open `~/dev/experiments/vault` as a vault. "Export to vault" in the UI (or the
`export-instructions` flow in a terminal) writes `Sessions/<date> <title>.md` and creates or
updates `Topics/<Concept>.md`, linked with `[[wikilinks]]`. Re-exporting overwrites the
session note and merges the topic notes.
