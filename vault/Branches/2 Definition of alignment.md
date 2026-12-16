---
tags: [branch]
status: resolved
created: 2026-12-07 03:28:38
---

# Definition of alignment

_Generated from the tutor's memory; edits here are overwritten._

Learner first guessed 'even offsets' for uint16_t, then was given the definition: an address is aligned for T if it is a multiple of sizeof(T). After a multi-day break they restated it from memory. They briefly doubted that 56 is aligned for uint64_t because it is not a power of two, but then correctly sorted 12 (uint32_t), 56 (uint64_t) and the 0x100x addresses. (Imported from session "Data alignment & linebench"; code in /home/archusr/dev/experiments/sessions/2026-12-06-data-alignment-linebench.)

**Where we left off:** Resolved; the learner applies the multiple-of-size rule correctly.

## What I can explain

- States aligned as 'any multiple of the byte size of T'
- Correctly classifies 12 as aligned for uint32_t and 56 as aligned for uint64_t
- Correctly identifies 0x1005 and 0x1006 as unaligned for uint32_t, and 0x1004 and 0x1008 as aligned
- Can separate the sizes being powers of two from the addresses being powers of two

## Misconceptions corrected

- Picked even offsets by guessing without a rule
- Listed multiples of 4 as 0, 4, 8, 16, skipping 12
- Thought 56 was a flawed example because it isn't a power of two; the rule uses multiples of the size, not powers of two

## Connections

- branch: [[Branches/4 Why aligned values never split a line|Why aligned values never split a line]]
- prereq: [[Branches/4 Why aligned values never split a line|Why aligned values never split a line]]
- prereq: [[Branches/3 Who cares CPU vs C|Who cares: CPU vs C]]
- prereq: [[Branches/1 What linebench is for|What linebench is for]]

## Skills

- what "aligned" means: 3/5
