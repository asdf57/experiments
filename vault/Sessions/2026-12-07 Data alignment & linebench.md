---
date: 2026-12-07
topic: Data alignment & linebench
tags: [session, c, alignment, cache, performance]
skills:
  "what \"aligned\" means": null
  "what the C standard says": null
  "what hardware does (traps vs. ok)": null
  "cache lines & why splits happen": null
  "the cost of a split (linebench)": null
  "safe unaligned reads (memcpy)": null
  "linebench mechanics": null
---

# Data alignment & linebench

Code: [[Workspaces/2026-12-06-data-alignment-linebench/RUN|RUN.md]] · Full conversation: [[Workspaces/2026-12-06-data-alignment-linebench/TRANSCRIPT|transcript]]

## Summary

The learner opened with the buffer setup in `linebench.c` (`NLINES * l1d_line_sz + l1d_line_sz`,
`aligned_alloc(4096, …)`, rounding up to 4096 and `memset`). We first split the topic into
linebench mechanics. The learner then asked to go back to the underlying question: why does a
`uint16_t` have alignment requirements, and why can't you simply read one from `buf + 5`?
We rebuilt the skill map around [[Data alignment]], with linebench as the experiment that
measures the cost of a [[Cache line split]]. The diagnostic has only just started. One question
is pending: which of `buf+4`, `buf+5` and `buf+6` (with `buf` at 0x1000) are aligned for a
`uint16_t`, which rule decides it, and how that changes for `uint32_t`.

## Skill map

| Skill | Level |
|---|---|
| what "aligned" means | ? |
| what the C standard says | ? |
| what hardware does (traps vs. ok) | ? |
| cache lines & why splits happen | ? |
| the cost of a split (linebench) | ? |
| safe unaligned reads (memcpy) | ? |
| linebench mechanics | ? |

All skills are still undiagnosed.

## What I can now explain

Nothing has been demonstrated yet. The one diagnostic answer so far was wrong (see below).

## Misconceptions corrected

- **Highest byte a linebench load touches.** The learner answered 16383, which is the last
  byte of 256 × 64-byte lines. But a load at line 255, offset 63, reads 8 bytes and reaches
  byte 255·64 + 63 + 7 = 16390. The extra `l1d_line_sz` in `size` exists to cover that
  overhang. *Not yet re-tested.*
- **`*(uint16_t*)buf[5]` vs. `*(uint16_t*)&buf[5]`.** `buf[5]` is the byte's *value*, so
  casting it treats that value as a pointer. The intended expression is `*(uint16_t*)(buf + 5)`.
  See [[Pointer casts in C]].

## Open questions / next steps

- Answer the pending diagnostic question on the alignment rule (address % sizeof(T)).
- Finish the diagnostic: the C standard ([[Strict aliasing]] and alignment UB), hardware
  behaviour (x86 tolerates unaligned access, some ARM/RISC-V cores trap), and cache lines.
- Run `linebench` and predict which rows get slower before looking at the output.
- Return to the original buffer-sizing lines once the concepts are in place.

## Code & experiments

- `mofs/experiments/alignment/linebench.c` is the benchmark being studied.
- `mofs/experiments/alignment/alignment.c` is a sibling experiment (not discussed yet).
- `experiments/sessions/2026-12-06-data-alignment-linebench/` is the session workspace
  (build commands in [[Workspaces/2026-12-06-data-alignment-linebench/RUN|RUN.md]]).
