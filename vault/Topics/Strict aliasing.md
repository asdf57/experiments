---
summary: C lets you access an object only through its own type or a char type; use memcpy to reinterpret bytes
tags: [topic, c, ub]
---

# Strict aliasing

C (C11 6.5p7) allows an object to be accessed only through an lvalue of a compatible type
(allowing for signed/unsigned and qualifier variants), or through a character type. Reading a
`uint8_t` buffer through a `uint16_t*` therefore breaks the rule when the buffer's effective
type is `uint8_t`. The optimizer may assume such accesses don't alias and reorder or drop them.
This is separate from [[Data alignment]], though both problems hit
`*(uint16_t*)(buf + 5)`.

The portable fix for both is `memcpy(&v, p, sizeof v)`, which compiles to a single load on
mainstream targets. (`-fno-strict-aliasing` disables the assumption in GCC and Clang.)

Sessions: [[2026-12-07 Data alignment & linebench]]
