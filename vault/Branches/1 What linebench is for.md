---
tags: [branch]
status: open
created: 2026-12-07 03:28:38
---

# What linebench is for

_Generated from the tutor's memory; edits here are overwritten._

Learner asked for Socratic help with linebench code (buffer sizing, aligned_alloc, memset). The learner first needed the experiment's overall goal, then reframed the question as why uint16_t reads like *(uint16_t*)buf[5] need alignment. The tutor corrected the expression to *(uint16_t*)&buf[5] and set a data-alignment skill map. The learner then asked what L1D means in linebench, and the tutor explained it as the level-1 data cache, where l1d_line_sz comes from sysconf(_SC_LEVEL1_DCACHE_LINESIZE) (64 bytes on this machine) and why the 256-line buffer must fit in L1D. (Imported from session "Data alignment & linebench"; code in /home/archusr/dev/experiments/sessions/2026-12-06-data-alignment-linebench.)

**Where we left off:** Pending question from the tutor: if the buffer were much bigger than L1D, which cost would end up in the timings, and why would that hide the split penalty being measured?

## What I can explain

- Recognised that they must understand the overall purpose of the experiment before reading the code
- Identified their real underlying question: why uint16_t has alignment conditions and why buf+5 can't just be read
- Asked what the L1D abbreviation means and wants the cache terms in linebench defined before reading the code

## Misconceptions corrected

- Wrote *(uint16_t*)buf[5], which uses the byte's value as a pointer instead of its address; the correct form is &buf[5]
- Answered 16383 for the highest byte touched, which is only the end of the 256 lines; loads can go past it

## Open questions

- If the buffer is much bigger than L1D, which cost enters the timings and how does that hide the split penalty? (pending)
- Why does size add an extra l1d_line_sz? (highest byte a load can touch, not 16383)
- How does l1d_line_sz from sysconf relate to the 64-byte line the CPU actually uses?

## Connections

- prereq: [[Branches/2 Definition of alignment|Definition of alignment]]

## Skills

- linebench mechanics: 1/5
