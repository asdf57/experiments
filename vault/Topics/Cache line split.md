---
summary: A load whose bytes span two cache lines needs both lines; it is slower and the effect is measurable with linebench
tags: [topic, cache, performance, alignment]
---

# Cache line split

The CPU moves memory between cache and core in fixed-size **cache lines**, typically 64 bytes
(`sysconf(_SC_LEVEL1_DCACHE_LINESIZE)` on Linux/glibc). An N-byte access at line offset `off`
stays inside one line when `off + N <= line_size`. Otherwise it **splits** across two lines,
and the hardware has to fetch and merge both. A naturally [[Data alignment|aligned]] access can
never split, because its size divides the line size. The aligned slots tile the line exactly.
For example, 8-byte slots start at 0, 8, …, 56, and the last one covers bytes 56–63. That
guarantee depends on the line size being a multiple of the value size. With hypothetical
60-byte lines, an 8-aligned value at 56 would cover 56–63 and cross into the next line at 60.
So the condition is that L must be a multiple of S. L ≥ S isn't enough, and neither is an even
L. Nothing is truncated when a value crosses a line, and nothing "doesn't fit": the program
chooses the address, and the hardware reads both lines and stitches the bytes together.
Unaligned accesses that stay inside one line are typically as fast as aligned ones on x86.

How to measure it (`linebench.c`): build a dependent chain of 8-byte loads, one per line across
256 lines that fit in L1d, so that every load is an L1 hit. Then compare the per-load latency
at offsets that stay inside a line with offsets 57–63, which cross into the next line. The
buffer needs one spare line at the end, because the last load can reach 7 bytes past the
final line.

Sessions: [[2026-12-07 Data alignment & linebench]], [[2026-12-13 Data alignment & linebench]]
