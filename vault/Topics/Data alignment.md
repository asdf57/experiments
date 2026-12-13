---
summary: An address is aligned for type T when it is a multiple of alignof(T); misaligned access is UB in C
tags: [topic, c, alignment]
---

# Data alignment

An address is **aligned for a type T** when it is a multiple of `alignof(T)`. For the basic
integer types that is usually their size: 2 for `uint16_t`, 4 for `uint32_t`, 8 for `uint64_t`.
For example, with `buf` at 0x1000, `buf+4` and `buf+6` are 2-byte aligned and `buf+5` is not.
"Aligned" means a multiple of the alignment, not a power of two. 12 is 4-aligned and 56 is
8-aligned. Powers of two matter for the *sizes*, not the addresses. For a power-of-two alignment, the test is `(addr & (align - 1)) == 0`.

Why it matters:

- **C standard.** Dereferencing a misaligned `T*` is undefined behaviour, even on hardware
  that tolerates it. The compiler is allowed to assume alignment, for example when it emits
  vector instructions. A cast like `*(uint16_t*)(buf + 5)` is also a [[Strict aliasing]] concern.
- **Hardware.** x86 handles most unaligned loads transparently. Some ARM, RISC-V and older
  cores trap or need several accesses instead.
- **Performance.** An unaligned access that straddles two cache lines (a [[Cache line split]])
  needs both lines and costs extra, and a page split costs more still. `linebench` measures
  this.
- **Safe portable read.** `memcpy(&v, p, sizeof v)` has defined behaviour for any address,
  and compilers lower it to a single load where the hardware allows.

Why "multiple of the size" is the chosen rule: size-aligned slots tile any block whose size is
a multiple of the value size, so they never straddle its boundary. Cache lines (64 bytes) and
pages (4096 bytes) are powers of two, and so are the integer sizes 2, 4 and 8. So a single rule
avoids cache line and page splits for every basic type. With a 60-byte line, an 8-aligned value
at 56 would split.

Rounding a value up to a multiple of a power-of-two `A`: `(x + A - 1) & ~(A - 1)`.

Sessions: [[2026-12-07 Data alignment & linebench]], [[2026-12-13 Data alignment & linebench]]
