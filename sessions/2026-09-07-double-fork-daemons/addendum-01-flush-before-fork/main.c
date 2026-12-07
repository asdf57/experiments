#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>
#include <stdint.h>
#include <stdbool.h>
#include <sys/prctl.h>
#include <string.h>
#include <sys/wait.h>


/*
 * This demonstrates why we need to flush our standard IO buffers prior to forking.
 * Without doing so, you'll find that the next time we flush in the child, it will
 * ALSO print out the same message!
 * */

int main(int argc, char *argv[]) {
    printf("This will be printed twice (once by parent, once by child)");

    switch (fork()) {
        case 0:
            // child
            break;
        case -1:
            // error
            perror("[parent] fork\n");
            exit(EXIT_FAILURE);
        default:
            break;
            // Parent (with the child's PID)
    }
}

