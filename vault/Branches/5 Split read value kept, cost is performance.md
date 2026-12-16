---
tags: [branch]
status: resolved
created: 2026-12-07 03:28:38
---

# Split read: value kept, cost is performance

_Generated from the tutor's memory; edits here are overwritten._

Split from [[Branches/4 Why aligned values never split a line|Why aligned values never split a line]].

Learner claimed a value crossing a line gets truncated or cut off. The tutor had them run splitread.c, which reads a uint64_t at offset 60 across the 64-byte boundary. The learner ran it before predicting, then clarified that they meant 'cut off in performance'. The tutor noted that the value comes back whole and the cost is only performance. (Imported from session "Data alignment & linebench"; code in /home/archusr/dev/experiments/sessions/2026-12-06-data-alignment-linebench.)

**Where we left off:** Resolved; the actual size of the split penalty is still to be measured with linebench.

## What I can explain

- Clarified that 'cut off' meant a performance penalty, not a lost value

## Misconceptions corrected

- Believed a value crossing a cache line is truncated; splitread shows all 8 bytes come back

## Open questions

- How large is the split penalty in ns per load (linebench)?

## Connections

- prereq: [[Branches/4 Why aligned values never split a line|Why aligned values never split a line]]

## Skills

- the cost of a split (linebench): ?/5
