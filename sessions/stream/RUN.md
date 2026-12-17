---
session: "Stream"
tags: [workspace]
---

# Stream workspace

One subfolder per topic; one section per artifact.

## alignment/unaligned_ubsan.c

Reads the same 2 bytes at `buf+5` twice: once with `memcpy`, once with a `*(uint16_t*)` cast.
Built with UBSan's alignment check, the cast is reported as undefined behaviour; `memcpy` is not.

```sh
cd alignment && mkdir -p build
cc -O0 -g -fsanitize=alignment -fno-sanitize-recover=alignment unaligned_ubsan.c -o build/unaligned_ubsan
./build/unaligned_ubsan; echo "exit $?"
```

Observed (x86-64): `memcpy: 0x1234`, then `runtime error: load of misaligned address ... for type 'uint16_t', which requires 2 byte alignment`, exit 1.
Note: the offset is `volatile` so the compiler can't fold the load away at compile time.
