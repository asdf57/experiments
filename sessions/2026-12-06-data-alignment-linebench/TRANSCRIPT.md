---
title: "Data alignment & linebench"
tags: [transcript]
created: 2026-12-07 03:28:38
state: {"topic": "Data alignment (and why linebench exists)", "focus": "what \"aligned\" means", "skills": [{"name": "what \"aligned\" means", "level": null}, {"name": "what the C standard says", "level": null}, {"name": "what hardware does (traps vs. ok)", "level": null}, {"name": "cache lines & why splits happen", "level": null}, {"name": "the cost of a split (linebench)", "level": null}, {"name": "safe unaligned reads (memcpy)", "level": null}, {"name": "linebench mechanics", "level": null}]}
---

# Data alignment & linebench

**You** · 2026-12-07 03:30:44

use the socratic tool to help me understand the linebench code. speifically stuff like:


<pasted_content id="971a">
    size_t size = NLINES * l1d_line_sz + l1d_line_sz;
    uint8_t *buf = aligned_alloc(4096, (size + 4095) & ~(size_t)4095);
    memset(buf, 0, size);               /* all zeros so v is always 0 */

</pasted_content id="971a">

**Tutor** · 2026-12-07 03:30:44

I'll read the code first so the questions match what's actually there.

I've read `linebench.c`. Here's how I'll split it up. The middle subskills cover the lines you pasted:

1. **Buffer sizing**: why `NLINES * l1d_line_sz + l1d_line_sz`
2. **Rounding arithmetic**: `(size + 4095) & ~(size_t)4095`
3. **Alignment choice**: why `aligned_alloc(4096, …)` and what it guarantees
4. **The zero-dependency trick**: `memset` to 0 together with `v & zero`
5. **Defeating the optimizer**: `volatile`, `noinline`, `sink`, `memcpy`
6. **Latency vs. throughput**: why the loop is a dependency chain
7. **Offsets and line crossing**: the offset list and the `offs[i] + 8 > l1d_line_sz` test
8. **Measurement method**: warm-up, best of `TRIALS`, ns/load

I'll start with a few questions, one at a time, to see what you already know. I won't teach anything until those are done.

**Question 1:** Suppose the line size is 64 bytes. `chase` reads 8 bytes starting at `buf + k*64 + off`, where `k` goes up to 255 and `off` can be as large as 63. What's the highest byte address (relative to `buf`) that a load can touch? Given that, why does the code add one extra `l1d_line_sz` to `size`?

**You** · 2026-12-07 03:30:44

16383 right? and im not sure. i think generally, i need to understand what the heck we're trying to do in general

**Tutor** · 2026-12-07 03:30:44

Not quite. 16383 is the last byte of the 256 lines (256 × 64 − 1), but a load can go past that. We'll come back to it. You're right that the overall goal comes first, because none of these lines make sense without it. I'm adding it as subskill 0, **what the experiment is for**.

Start with the output, not the setup code. Lines 53 and 62–63 print a table with one row per offset:

```
offset    ns/load
     0      ...
     1      ...
    ...
    60      ...   <- crosses line
```

**Question:** From the column headings and that `<- crosses line` label, what single quantity is the program measuring for each row, and what result do you think the author expects to differ between the rows with the label and the rows without it?

**You** · 2026-12-07 03:30:44

even more general. let's  start from the beggining of what this is even trying to measure. originally i was trying to understand why the heck we have these alignment conditions for a uint16_t and why you can't just, given a buffer buf, directly read *(uint16_t*)buf[5];

**Tutor** · 2026-12-07 03:30:44

That's the right place to start. linebench exists to answer your original question: what actually goes wrong when you read a `uint16_t` from an odd address? I'll set the code aside for now and change the map:

```
Topic: Data alignment (and why linebench exists)    overall: ░░░░░░░░░░  0%
-------------------------------------------------------------------------
0 what "aligned" means                ░░░░░░░░░░  ?/5
1 what the C standard says            ░░░░░░░░░░  ?/5
2 what hardware does (traps vs. ok)   ░░░░░░░░░░  ?/5
3 cache lines & why splits happen     ░░░░░░░░░░  ?/5
4 the cost of a split (linebench!)    ░░░░░░░░░░  ?/5
5 safe unaligned reads (memcpy)       ░░░░░░░░░░  ?/5
6 linebench mechanics (your lines)    ░░░░░░░░░░  ?/5
-------------------------------------------------------------------------
```

One thing before we start: `*(uint16_t*)buf[5]` doesn't do what you meant. `buf[5]` is the byte stored at index 5, not its address, so that expression treats the byte's value as a pointer. You meant `*(uint16_t*)&buf[5]`, or equivalently `*(uint16_t*)(buf + 5)`. We'll use that version from here on.

**Question 1:** Take `buf` to sit at address 0x1000. Which of `buf+4`, `buf+5` and `buf+6` are "aligned" addresses for a `uint16_t`? What rule did you use to decide, and how would it change for a `uint32_t`?
