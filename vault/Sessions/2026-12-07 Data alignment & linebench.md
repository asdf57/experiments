---
date: 2026-12-07
topic: Data alignment & linebench
tags: [session, c, alignment, cache, performance]
skills:
  "what \"aligned\" means": 3
  "what the C standard says": 1
  "what hardware does (traps vs. ok)": 1
  "cache lines & why splits happen": 2
  "the cost of a split (linebench)": null
  "safe unaligned reads (memcpy)": null
  "linebench mechanics": null
---

# Data alignment & linebench

Code: [[Workspaces/2026-12-06-data-alignment-linebench/RUN|RUN.md]] · Full conversation: [[Workspaces/2026-12-06-data-alignment-linebench/TRANSCRIPT|transcript]]

![[Workspaces/2026-12-06-data-alignment-linebench/whiteboard.png]]

## Summary

The learner started from the buffer setup in `linebench.c`, then asked to go back to the
underlying question: why does a `uint16_t` need alignment, and why can't you just read one
from `buf + 5`? We rebuilt the map around [[Data alignment]], with linebench as the experiment
that measures the cost of a [[Cache line split]].

We covered three things:

- **The definition.** An address is aligned for T if it's a multiple of `alignof(T)`, which is
  the size for plain integer types. The learner had guessed "even" for `uint16_t`.
- **Who cares.** The learner objected that offset 5 is fine if it's in the same cache line. We
  separated three questions: what "aligned" means, what the CPU does (x86 and ARM64 tolerate
  ordinary unaligned loads; older ARM, SPARC and some MIPS/RISC-V cores trap), and what C says
  (UB, so the compiler may assume alignment). This was explained to the learner, not yet
  tested.
- **Why the rule prevents splits.** Size-aligned slots tile a 64-byte line exactly. The guarantee
  depends on the line size being a multiple of the value size.

**Pending question:** state the general rule (L must be a multiple of S) and explain why
2, 4, 8 and 64 all work together (they are powers of two).

## Skill map

| Skill | Level |
|---|---|
| what "aligned" means | 3 |
| what the C standard says | 1 |
| what hardware does (traps vs. ok) | 1 |
| cache lines & why splits happen | 2 |
| the cost of a split (linebench) | ? |
| safe unaligned reads (memcpy) | ? |
| linebench mechanics | ? |

## What I can now explain

- With `buf` at 0x1000, `buf+4` and `buf+6` are 2-byte aligned and `buf+5` isn't. (This was a
  guess at first, and the rule came later.)
- A `uint16_t` at an even address can't split a 64-byte line. The even starting points give
  2-byte slots that fit the line exactly: 0–1, …, 62–63.
- The last 8-aligned offset in a 64-byte line is 56, and a `uint64_t` there covers bytes 56–63.
- With 60-byte lines, an 8-aligned `uint64_t` at 56 covers 56–63 and *does* split. Alignment
  alone doesn't prevent splits. The line size has to be a multiple of the value size.

## Misconceptions corrected

- **The highest byte a linebench load touches is 16383.** It's 16390 (line 255, offset 63,
  plus 7 more bytes). The extra `l1d_line_sz` in `size` covers that overhang. *Not yet
  re-tested.*
- **`*(uint16_t*)buf[5]`.** `buf[5]` is a value, not an address. The intended expression is
  `*(uint16_t*)(buf + 5)`. See [[Pointer casts in C]].
- **"A uint16 fits anywhere in a 64-byte line."** It doesn't: one at offset 63 spans 63–64 and
  splits. Only even starting offsets are safe.
- **"If it's within one cache line, alignment doesn't matter."** That's partly true for x86
  *performance*, but other CPUs trap and C makes it UB. See [[Strict aliasing]] for the related
  type rule.
- Small slips that were fixed during the session: a 2-byte value covers 0–1, not 0–2; a
  `uint64_t` at 56 covers 56–63, not 60–66.

## Open questions / next steps

- Answer the pending generalisation question (L a multiple of S; powers of two).
- Test the C-standard and hardware material, which was explained but not tested: why UB
  matters even on x86.
- Run `linebench`, predict which offsets are slower and check the prediction.
- Return to the buffer sizing (`+ l1d_line_sz`) and the `(size + 4095) & ~4095` rounding.
- Later: [[Endianness]], which came up when the learner called byte 56 "least significant".

## Code & experiments

- `mofs/experiments/alignment/linebench.c` is the benchmark under study. It hasn't been run in
  the session yet.
- `mofs/experiments/alignment/alignment.c` is a sibling experiment (not discussed yet).
- `experiments/sessions/2026-12-06-data-alignment-linebench/whiteboard.png` is the session whiteboard (with `whiteboard.json`).
- `experiments/sessions/2026-12-06-data-alignment-linebench/` is the workspace, with build
  commands in [[Workspaces/2026-12-06-data-alignment-linebench/RUN|RUN.md]].
