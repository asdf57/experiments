---
tags: [branch]
status: open
created: 2026-12-07 03:28:38
---

# Why aligned values never split a line

_Generated from the tutor's memory; edits here are overwritten._

Split from [[Branches/2 Definition of alignment|Definition of alignment]].

Learner worked out that uint16_t at even addresses tile a 64-byte line (0-1 through 62-63), so none can cross. A 60-byte hypothetical line showed that an aligned uint64_t at 56 covers 56-63 and splits. After wrong guesses (L>=S, L a multiple of 2, floor of L/S) they reached 'L is a multiple of S', with help. They then asked what happens when other data is already in the line, and the tutor said the address alone decides the line and offset. (Imported from session "Data alignment & linebench"; code in /home/archusr/dev/experiments/sessions/2026-12-06-data-alignment-linebench.)

**Where we left off:** Why does 64 satisfy 'L multiple of S' for S=2,4,8,16 at once, and what S would break it? Also the unanswered struct offsets question for p->c and p->x.

## What I can explain

- Sees that even-aligned uint16_t slots fit a 64-byte line exactly, 0-1 through 62-63
- Computed that the last 8-aligned offset in a 64-byte line is 56, covering 56-63
- Concluded that an aligned uint64_t at 56 splits in a 60-byte line
- Computed 8 slots in a 64-byte line versus 7 whole slots in a 60-byte line
- Arrived at 'L must be a multiple of S' (with help)

## Misconceptions corrected

- Argued 'a uint16 fits anywhere in 64 bytes because 64 mod 2 is 0', which ignores alignment
- Said 64-byte lines hold 8 bytes, confusing slot count with size
- Proposed L>=S and then 'L is a multiple of 2' as the condition; 60 satisfies both and still splits
- Thought a cache line decides where values get placed; actually the address alone determines line and offset
- Mixed up qword (8 bytes) with a 64-byte line

## Open questions

- Why does 64 work for S=2,4,8,16 simultaneously, and which S breaks it?
- Does the learner still hold the rule when asked again later without hints?

## Connections

- branch: [[Branches/5 Split read value kept, cost is performance|Split read: value kept, cost is performance]]
- branch: [[Branches/6 Struct padding and packed structs|Struct padding and packed structs]]
- prereq: [[Branches/2 Definition of alignment|Definition of alignment]]
- prereq: [[Branches/5 Split read value kept, cost is performance|Split read: value kept, cost is performance]]
- relates: [[Branches/6 Struct padding and packed structs|Struct padding and packed structs]]

## Skills

- cache lines & why splits happen: 2/5
