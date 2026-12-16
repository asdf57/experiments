---
tags: [branch]
status: open
created: 2026-12-07 03:28:38
---

# Struct padding and packed structs

_Generated from the tutor's memory; edits here are overwritten._

Split from [[Branches/4 Why aligned values never split a line|Why aligned values never split a line]].

The learner asked about data already in a line, and the tutor introduced struct padding with struct {uint8_t c; uint64_t x;}. The learner asked how a byte at offset 0 and a qword at offset 8 can coexist, and the tutor explained padding and supplied padding.c. The learner then concluded that only the compiler prevents misalignment and that a qword could start at offset 1. The tutor confirmed this with __attribute__((packed)) and tied it back to the cast in *(uint16_t*)(buf+5). (Imported from session "Data alignment & linebench"; code in /home/archusr/dev/experiments/sessions/2026-12-06-data-alignment-linebench.)

**Where we left off:** Predict, then run ./build/padding for both structs (offsetof c, offsetof x, sizeof, alignof). Then: who chose buf+5, and what does the cast falsely promise?

## What I can explain

- Realised that padding must exist for a uint64_t to sit at offset 8 after a 1-byte member
- Inferred that the compiler is what normally keeps members aligned, and that a qword could hypothetically start at offset 1

## Open questions

- What are offsetof c, offsetof x, sizeof and alignof for the normal and packed structs?
- Who chose buf+5, and what does the cast promise the compiler?

## Connections

- relates: [[Branches/4 Why aligned values never split a line|Why aligned values never split a line]]
- relates: [[Branches/3 Who cares CPU vs C|Who cares: CPU vs C]]

## Skills

- safe unaligned reads (memcpy): ?/5
