# The stream: one timeline, many branches

Design for replacing one-thread-per-session with a single lifelong conversation whose
memory is rebuilt every turn. Background: `reports/Graph based learning tutor design.md`
and `reports/Graph tutor interaction alternatives.md`.

## The shape

- **Trunk**: one timeline of everything the learner asks, in order. It is the only place
  they type. There is no "new session".
- **Branches**: topics that split off when the learner pivots. A branch has a parent (the
  branch it split from), so they form a tree. A branch is `open`, `paused` or `resolved`.
- **Links**: typed edges between any two branches (`relates`, `prereq`, `contrasts`,
  `example`), wherever they sit in the tree. Time is a tree, knowledge is a web.

The learner never files anything. The tutor decides which branch each turn belongs to and
says so in its `<state>` block; the learner can correct it with one click.

## Memory

| Layer | Holds | Stored in | Written |
|---|---|---|---|
| 1. Episodes | every message, code run and tool call, tagged with a branch | SQLite `messages.branch_id` | as it happens |
| 2. Branch summaries | per branch: summary, where we left off, insights, open questions, corrected misconceptions | SQLite `branches`, mirrored to `vault/Branches/` | after each turn, by a cheap background "librarian" call (Haiku, no tools, ~600 tokens of overhead) |
| 3. Knowledge | skill levels (one global map, each skill tagged with a branch), links, topic notes | SQLite `skills`, `links`; `vault/Topics/` | from the tutor's `<state>` each turn; topic notes on export |
| 4. Working context | what the tutor sees this turn | built per turn, never stored except as a manifest | every turn |

Nothing is ever compacted away: layer 1 is complete, and layers 2-4 are views over it.

## A turn

1. The learner sends a message (optionally with a branch hint from the UI: "continue X"
   or "new branch").
2. The server builds the working context:
   - **Branch index**: every branch as one line (`#id title [status] — left off …`).
   - **Current branch** (the hint, else the branch of the last turn): full summary, plus its
     parent's summary line.
   - **Relevant branches**: up to 3 more, chosen by links from the current branch and by
     word overlap between the message and each branch's title and summary. Full summaries.
   - **Recent trunk**: the last 8 messages in time order, whatever branch, each tagged.
   - **Skills**: the global map, one line per skill.
   - Code the learner ran since the last reply (as before).
   - How to pull more: `python3 tutor/server.py recall <branch-id>` prints a branch's
     summary and its full exchanges.
3. One fresh `claude -p` call (no `--resume`: the context above *is* the memory), in the
   stream workspace, with the tutor's usual tools.
4. The reply ends with a `<state>` block that now also says which branch this turn
   belongs to (existing id, or `{"new": title, "parent": id}`), new links, status changes,
   and the skills it touched.
5. The server stores the turn under that branch (user message too), records which
   branches were loaded (the "recalled" line), merges skills and links, then runs the
   librarian in the background to update the branch summary and its vault note.

## Screen

- Left sidebar: **Stream** at the top; old sessions below under "Earlier sessions"
  (still usable as before, and searchable).
- Main column: the trunk. Each of your messages carries a branch chip; under it, what the
  tutor recalled. Clicking a chip filters the stream to that branch (and its sub-branches);
  the chip menu also moves a turn to another branch.
- Right panel: the branch tree (status dot, title, where we left off, links), with the
  skills of the selected branch underneath. **Continue** pins the next message to that
  branch; **New branch** forces a split.

## Code and files

One workspace, `sessions/stream/`, as the tutor's working directory. The tutor keeps code
for each topic in a subfolder and documents it in `RUN.md`. The whiteboard and inline code
cells work as in sessions.

## Migration

`python3 tutor/server.py import-session <id>` copies an old session's messages into the
stream, asks the librarian to split them into branches (one call over the whole
transcript), writes the branch summaries, and carries the old skill map over. The old
session stays as it was.

## Why not keep `--resume`

A resumed Claude Code session grows until it is compacted, and compaction decides what is
lost. Rebuilding the context per turn keeps it small and focused for months of use, at the
cost of possibly not loading something relevant; the branch index, the `recall` command
and the visible "recalled" line exist to catch that.

## Review (Anki-style)

A branch joins the review schedule once the librarian records something the learner showed
they understand (first review a day later). **Review** opens a focused dialog, separate from
the stream: one recall question at a time, written from the branch's notes (aimed at a
misconception they corrected, never repeating the last 4 questions). The learner answers from
memory, gets 2-4 sentences of feedback and a suggested grade, and confirms a grade
(again / hard / good / easy, keys 1-4). Interval × 0.4 / 1.3 / 2.5 / 3.5, capped at a year;
reviewing early counts for less. Each review is logged (`reviews` table) and leaves a one-line
collapsed card in the stream, so retention can be measured over weeks.

In the stream the tutor does not quiz on due material; it only asks for a one-line recall when
the current question builds on an earlier branch, and grades that in `<state>` too.

## Not in v1

Embeddings (word overlap first; add a local embedding model when there are hundreds of
branches), a canvas view of the tree, teach mode.

## Quick questions and lessons

- `questions`: what the learner jotted (Q), filed in the background by one Sonnet call
  (`file_question`): self-contained rewrite, a note for the tutor, branch or new topic, related
  branches, concepts. Status filing → open → asked → answered (or dismissed). `build_context` lists
  the most relevant open ones; the tutor raises one when it fits and reports `answered`.
- `lessons`: `plan_lesson` turns open questions into 2-6 steps (goal, the questions it answers,
  a diagnostic check, a hands-on activity), ordered by prerequisites, using branch notes to skip
  what the learner knows and aim at past misconceptions. Starting one marks it active; its plan is
  in every turn's memory until the tutor reports `lesson: {"done": true}` (or the learner ends it).
- `terms`: the glossary. The librarian's notes call also returns up to 5 term suggestions per
  batch (status suggested, attached to the tutor reply); the learner keeps or dismisses them. A
  selection picked in the chat is defined by one Haiku call (`define_term`) using its message as
  context. Saved terms are written to `vault/Glossary.md`, grouped by branch.
