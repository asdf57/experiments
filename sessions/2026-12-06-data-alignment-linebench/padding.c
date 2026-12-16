/* padding.c: where does the compiler put struct members, and how big is the struct? */
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

struct s { uint8_t c; uint64_t x; };

int main(void){
    printf("offsetof(c) = %zu\n", offsetof(struct s, c));
    printf("offsetof(x) = %zu\n", offsetof(struct s, x));
    printf("sizeof(struct s) = %zu\n", sizeof(struct s));
    printf("alignof(struct s) = %zu\n", _Alignof(struct s));
    return 0;
}
