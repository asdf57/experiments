/* splitread.c: read a uint64_t that starts 4 bytes before a cache-line boundary.
 * Question: does the value come back whole, or "cut off"? */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void){
    uint8_t *buf = aligned_alloc(64, 128);         /* two 64-byte cache lines: 0..63, 64..127 */
    for (int i = 0; i < 128; i++) buf[i] = i;      /* byte at offset i holds the value i */

    uint64_t v;
    memcpy(&v, buf + 60, sizeof v);                /* bytes 60..67: straddles the boundary at 64 */

    printf("bytes 60..67 in memory:");
    for (int i = 60; i < 68; i++) printf(" %02x", buf[i]);
    printf("\nuint64_t read from offset 60: 0x%016llx\n", (unsigned long long)v);
    free(buf);
    return 0;
}
