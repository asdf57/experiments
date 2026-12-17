---
tags: [branch]
status: open
created: 2026-12-07 03:28:38
---

# Struct padding and packed structs

_Generated from the tutor's memory; edits here are overwritten._

Split from [[Branches/4 Why aligned values never split a line|Why aligned values never split a line]].

The branch covered struct padding and packed structs, using struct {uint8_t c; uint64_t x;}. The learner saw that padding is needed to put a uint64_t at offset 8, then concluded that the compiler is what normally keeps members aligned and that a packed struct could put a qword at offset 1. The tutor confirmed this with __attribute__((packed)) and linked it to the unaligned cast *(uint16_t*)(buf+5). Imported from session "Data alignment & linebench". The learner's latest message asked for a progress check on linebench, and the tutor's reply listed what remains: the memcpy-vs-cast question, the benchmark mechanics, and a run with predictions.

**Where we left off:** Predict offsetof(x) and sizeof for the normal and packed structs, then run ./build/padding in sessions/2026-12-06-data-alignment-linebench (also offsetof c, alignof); then answer who chose buf+5 and what the cast falsely promises.

## What I can explain

- Realised that padding must exist for a uint64_t to sit at offset 8 after a 1-byte member
- Inferred that the compiler is what normally keeps members aligned, and that a qword could hypothetically start at offset 1

## Open questions

- What are offsetof c, offsetof x, sizeof and alignof for the normal and packed structs?
- Who chose buf+5, and what does the cast promise the compiler?
- Why does chase() make each load depend on the previous one via v & zero, and why is zero volatile?
- Why does linebench keep the best of 7 trials, and why does size include one extra line?

## Connections

- relates: [[Branches/4 Why aligned values never split a line|Why aligned values never split a line]]
- relates: [[Branches/3 Who cares CPU vs C|Who cares: CPU vs C]]

## Skills

- safe unaligned reads (memcpy): ?/5
