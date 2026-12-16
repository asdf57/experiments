/* padding.c: where does the compiler put struct members, and how big is the struct? */
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

struct s { uint8_t c; uint64_t x; };
struct __attribute__((packed)) p { uint8_t c; uint64_t x; };   /* GCC/Clang: no padding */

int main(void){
    printf("offsetof(c) = %zu\n", offsetof(struct s, c));
    printf("offsetof(x) = %zu\n", offsetof(struct s, x));
    printf("sizeof(struct s) = %zu\n", sizeof(struct s));
    printf("alignof(struct s) = %zu\n", _Alignof(struct s));
    printf("--- packed ---\n");
    printf("offsetof(c) = %zu\n", offsetof(struct p, c));
    printf("offsetof(x) = %zu\n", offsetof(struct p, x));
    printf("sizeof(struct p) = %zu\n", sizeof(struct p));
    printf("alignof(struct p) = %zu\n", _Alignof(struct p));
    return 0;
}
