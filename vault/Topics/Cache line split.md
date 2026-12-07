---
summary: A load whose bytes span two cache lines needs both lines; it is slower and the effect is measurable with linebench
tags: [topic, cache, performance, alignment]
---

# Cache line split

The CPU moves memory between cache and core in fixed-size **cache lines**, typically 64 bytes
(`sysconf(_SC_LEVEL1_DCACHE_LINESIZE)` on Linux/glibc). An N-byte access at line offset `off`
stays inside one line when `off + N <= line_size`. Otherwise it **splits** across two lines,
and the hardware has to fetch and merge both. A naturally [[Data alignment|aligned]] access can
never split, because its size divides the line size.

How to measure it (`linebench.c`): build a dependent chain of 8-byte loads, one per line across
256 lines that fit in L1d, so that every load is an L1 hit. Then compare the per-load latency
at offsets that stay inside a line with offsets 57–63, which cross into the next line. The
buffer needs one spare line at the end, because the last load can reach 7 bytes past the
final line.

Sessions: [[2026-12-07 Data alignment & linebench]]
