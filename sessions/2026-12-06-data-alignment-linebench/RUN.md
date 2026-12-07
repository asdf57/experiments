---
session: "Data alignment & linebench"
tags: [workspace]
---

# Workspace: Data alignment & linebench

Working toward understanding why reading a `uint16_t` from an odd address (e.g.
`*(uint16_t*)(buf + 5)`) needs care, using `linebench.c` as the experiment that measures what
an unaligned load costs when it crosses a cache line.
Session note: [[2026-12-07 Data alignment & linebench]]. Transcript: [[TRANSCRIPT]].

Nothing has been created in this workspace yet. The only code so far is outside it:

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
