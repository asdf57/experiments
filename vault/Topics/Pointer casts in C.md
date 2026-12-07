---
summary: Cast the address, not the value - *(T*)&buf[i] or *(T*)(buf+i), never *(T*)buf[i]
tags: [topic, c, pointers]
---

# Pointer casts in C

`buf[i]` is the same as `*(buf + i)`: it is the **value** stored there, not an address.

- `*(uint16_t*)buf[5]` takes the byte value at index 5, converts it to a pointer and
  dereferences it. That is almost certainly a crash or garbage.
- `*(uint16_t*)&buf[5]` and `*(uint16_t*)(buf + 5)` reinterpret the bytes starting at index 5
  as a `uint16_t`. That is what was meant. It can still be undefined behaviour because of
  [[Data alignment]] and [[Strict aliasing]], and the safe form is
  `uint16_t v; memcpy(&v, buf + 5, sizeof v);`.

Sessions: [[2026-12-07 Data alignment & linebench]]
