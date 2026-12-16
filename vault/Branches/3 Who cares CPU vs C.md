---
tags: [branch]
status: paused
created: 2026-12-07 03:28:38
---

# Who cares: CPU vs C

_Generated from the tutor's memory; edits here are overwritten._

Learner argued that a load at offset 5 inside one cache line should be fine, and asked whether C or the CPU cares about alignment. Tutor explained that x86 and ARM64 handle ordinary misaligned loads, while some architectures trap. The C standard makes a misaligned dereference undefined behaviour, so the compiler may assume alignment. (Imported from session "Data alignment & linebench"; code in /home/archusr/dev/experiments/sessions/2026-12-06-data-alignment-linebench.)

**Where we left off:** Returns at the end of turn 24: who chose buf+5, and what does the cast falsely tell the compiler?

## What I can explain

- Correctly reasons that on x86 a misaligned access inside one cache line should cost about the same as an aligned one

## Open questions

- Is *(uint16_t*)(buf+5) UB, and what does the cast promise the compiler?

## Connections

- prereq: [[Branches/2 Definition of alignment|Definition of alignment]]
- relates: [[Branches/6 Struct padding and packed structs|Struct padding and packed structs]]

## Skills

- what the C standard says: 1/5
- what hardware does (traps vs. ok): 1/5
