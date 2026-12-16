---
session: "Data alignment & linebench"
tags: [workspace]
---

# Workspace: Data alignment & linebench

Working toward understanding why reading a `uint16_t` from an odd address (e.g.
`*(uint16_t*)(buf + 5)`) needs care, using `linebench.c` as the experiment that measures what
an unaligned load costs when it crosses a cache line.
Session notes: [[2026-12-13 Data alignment & linebench]] (latest), [[2026-12-07 Data alignment & linebench]]. Transcript: [[TRANSCRIPT]].

The workspace contains `splitread.c` (below) and the session whiteboard (`whiteboard.png`, with its data in
`whiteboard.json`), which is embedded in the session note. All code so far is outside the workspace:

- `~/dev/mofs/experiments/alignment/linebench.c` is the benchmark under study.
- `~/dev/mofs/experiments/alignment/alignment.c` is a sibling experiment (not discussed yet).

## linebench (outside code)

It times a dependent chain of 8-byte loads (`memcpy` into a `uint64_t`) at offsets
0, 1, 4, 8, 16, 32 and `line_size-12 .. line_size-1` inside each of 256 cache lines. Offsets
where `off + 8 > line_size` are flagged `<- crosses line`. It prints the best-of-7 ns/load for
each offset.

Build and run from this directory (the binary goes in `build/`, which git ignores):

```sh
mkdir -p build
gcc -O2 -Wall -o build/linebench ~/dev/mofs/experiments/alignment/linebench.c
./build/linebench
```

Inspect the hot loop to check that the compiler kept one 8-byte load per iteration:

```sh
objdump -d --no-show-raw-insn build/linebench | grep -A25 '<chase>:'
```

Observed so far: it builds cleanly at `-O2` apart from a harmless `sink set but not used`
warning. We have not run it during the session yet. The prediction exercise (which rows get
slower, and why) is still to come.

## Whiteboard

`whiteboard.png` is the session's whiteboard sketch, rendered from `whiteboard.json`. It is
embedded in [[2026-12-13 Data alignment & linebench]] and [[2026-12-07 Data alignment & linebench]].

## Thought experiment so far (no code)

- 2-byte values at even offsets tile a 64-byte line exactly (0–1 … 62–63), so they never split.
- An 8-byte value at offset 56 covers 56–63, which is the end of the line.
- With hypothetical 60-byte lines, the same 8-aligned value at 56 would cross into the next
  line at 60. That shows alignment only prevents splits when the line size is a multiple of
  the value size.
- Counting whole slots: 64/8 = 8 and 60/8 = 7 with 4 bytes left over. The aligned slot that
  starts at 56 still exists in memory and straddles the 60-byte boundary. (Pending: the learner
  is still to state "L must be a multiple of S".)

## splitread.c

This tests the idea that a value crossing a cache line gets "cut off". It fills two 64-byte
lines so that the byte at offset i holds the value i. Then it reads a `uint64_t` from offset
60, which covers bytes 60–67 and straddles the line boundary at 64.

```sh
mkdir -p build
gcc -O2 -Wall -o build/splitread splitread.c
./build/splitread
```

Observed (2026-12-14): the learner ran it without making a prediction first.

```
bytes 60..67 in memory: 3c 3d 3e 3f 40 41 42 43
uint64_t read from offset 60: 0x434241403f3e3d3c
```

All 8 bytes come back, including 0x40–0x43 from the second line, so nothing is cut off. The
bytes print in reverse order because x86 is little-endian, which is a separate topic.

## padding.c

This shows the padding a compiler inserts so that every struct member is aligned. It prints
`offsetof`, `sizeof` and `alignof` for `struct s { uint8_t c; uint64_t x; }`, and the same
for a `__attribute__((packed))` copy where the padding is turned off and `x` lands at offset 1.

```sh
mkdir -p build
gcc -O2 -Wall -o build/padding padding.c
./build/padding
```

Observed (2026-12-16): the learner ran it without making a prediction first.

```
offsetof(c) = 0
offsetof(x) = 8
sizeof(struct s) = 16
alignof(struct s) = 8
--- packed ---
offsetof(c) = 0
offsetof(x) = 1
sizeof(struct p) = 9
alignof(struct p) = 1
```

In the normal struct, 7 padding bytes (1–7) put `x` at the aligned offset 8. In the packed
struct, `x` sits at offset 1, which is misaligned, and the compiler knows it and generates safe
code to access it.

Note: `uint8_t *buf = ...; uint16_t v = *(uint16_t*)(buf + 5);` was an illustrative fragment
from the chat, not a compilable program, so running it as a cell fails as expected.
