---
date: 2026-12-13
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

Code: [[Workspaces/2026-12-06-data-alignment-linebench/RUN|RUN.md]] · Full conversation: [[Workspaces/2026-12-06-data-alignment-linebench/TRANSCRIPT|transcript]] · Previous export: [[2026-12-07 Data alignment & linebench]]

![[Workspaces/2026-12-06-data-alignment-linebench/whiteboard.png]]

## Summary

This continues the session that began on 2026-12-07 with the question: why can't you just read
`*(uint16_t*)(buf + 5)`? `linebench.c` is the experiment that measures one part of the answer,
the cost of a [[Cache line split]].

**Earlier parts (2026-12-07):**
- The definition of [[Data alignment]].
- "Who cares" split into three questions: what the word means, what the CPU does, what C says.
- The tiling argument: 2-byte slots at even offsets fill a 64-byte line exactly.
- A made-up 60-byte line, where an 8-aligned `uint64_t` at 56 splits.

**After a few days' break (this part):**
- **Spaced review.** The learner recalled the definition unaided and applied it correctly.
- **Powers of two.** This cleared up the confusion between "aligned" and "power of two" that
  had made the learner doubt the 56 example.
- **The condition on L and S.** We worked toward it in steps. The learner proposed "L ≥ S",
  then "L is a multiple of 2". Both are refuted by the 60/8 example. They then counted whole
  slots (8 in 64 bytes, 7 in 60 bytes).

**Pending question:** what happens to the aligned slot that starts in the 4 leftover bytes of
a 60-byte line, and what condition on L and S makes the leftover zero? The target answer is
that L must be a multiple of S.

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

- **The definition, from memory after a break.** An address is aligned for `T` when it's a
  multiple of T's byte size.
- **Applying it.** 12 is aligned for `uint32_t` and 56 for `uint64_t`. Of 0x1004, 0x1005,
  0x1006 and 0x1008, only 0x1005 and 0x1006 are misaligned for `uint32_t`.
- **The tiling picture.** 2-byte values at even offsets tile a 64-byte line (0–1 … 62–63) and
  never split. The last 8-aligned offset in a 64-byte line is 56 (bytes 56–63).
- **Counting slots.** A 64-byte line holds 8 whole 8-byte slots and a 60-byte line holds 7.

## Misconceptions corrected

- **"An aligned address has to be a power of two"** (implied by listing 0, 4, 8, 16 and by
  calling 56 "flawed"). Alignment means a multiple of the size; powers of two only matter for
  the *sizes*. Corrected and confirmed on recall (12, 56).
- **"L ≥ S is enough to avoid splits"** and **"L just needs to be a multiple of 2."** Both are
  refuted by 60-byte lines: 60 ≥ 8 and 60 is even, yet an aligned `uint64_t` at 56 splits.
  The correct condition (L a multiple of S) is still unresolved.
- **"Just store 7 values in a 60-byte line."** The program decides where values go, not the
  cache, and memory continues past the line boundary. So an aligned value can sit at 56 and
  straddle the boundary at 60.
- **"A value that doesn't fit gets truncated"** (still open). A value that crosses a line isn't
  truncated: the hardware fetches both lines. This needs testing next.
- From 2026-12-07: the highest byte linebench touches is 16390, not 16383 (not yet re-tested),
  and `*(uint16_t*)buf[5]` should be `*(uint16_t*)(buf + 5)` (see [[Pointer casts in C]]).

## Open questions / next steps

- Finish the pending question: L must be a multiple of S, and powers-of-two sizes (2, 4, 8, 64)
  make that true for every type at once.
- Test the "truncated" idea: what does the hardware actually do with a split load?
- Re-test the C-standard and hardware material ([[Strict aliasing]], UB, trapping CPUs).
- Run `linebench`, predict which offsets are slow and check against the output.
- Return to the buffer sizing (`+ l1d_line_sz`) and the `(size + 4095) & ~4095` rounding.
- Later: [[Endianness]].

## Code & experiments

- `mofs/experiments/alignment/linebench.c` is the benchmark under study. It hasn't been run in
  the session yet.
- `mofs/experiments/alignment/alignment.c` is a sibling experiment (not discussed yet).
- `experiments/sessions/2026-12-06-data-alignment-linebench/whiteboard.png` is the session
  whiteboard (with `whiteboard.json`).
- `experiments/sessions/2026-12-06-data-alignment-linebench/` is the workspace, with build
  commands in [[Workspaces/2026-12-06-data-alignment-linebench/RUN|RUN.md]].
