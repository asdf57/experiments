#include <stdint.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    uint8_t buf[16] = {0, 1, 2, 3, 4, 0x34, 0x12, 7};

    uint16_t a;
    memcpy(&a, buf + 5, 2);              /* byte copy: no alignment promised */
    printf("memcpy: 0x%04x\n", a);

    volatile int off = 5;
    uint16_t b = *(uint16_t *)(buf + off); /* cast: promises buf+5 is 2-aligned */
    printf("cast:   0x%04x\n", b);
    return 0;
}
