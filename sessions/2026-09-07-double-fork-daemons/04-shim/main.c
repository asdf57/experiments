#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>
#include <stdint.h>
#include <stdbool.h>
#include <sys/prctl.h>
#include <sys/wait.h>

int main(int argc, char *argv[]) {
    pid_t reaped;
    int status;

    if (prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0) == -1) {
            perror("[parent] prctl");
            exit(EXIT_FAILURE);
    }

    fflush(stdout);
    fflush(stderr);
    switch (fork()) {
        case 0:
            // child
            printf("[child] I am the child\n");
            break;
        case -1:
            // error
            perror("[parent] fork\n");
            exit(EXIT_FAILURE);
        default:
            // Parent (with the child's PID)
            printf("[parent] I am the parent. My child's PID is %jd\n", (intmax_t) getpid());

            // Reap the children
            while((reaped = wait(&status)) > 0) {
                printf("[parent] Parent reaped PID %jd\n", (intmax_t) reaped);
                if (WIFEXITED(status)) {
                        printf("[parent] PID %jd exited with status %d\n",
                                (intmax_t) reaped,
                                WEXITSTATUS(status));
                } else if (WIFSIGNALED(status)) {
                        printf("[parent] PID %jd killed by signal %d\n",
                                (intmax_t) reaped,
                                WTERMSIG(status));
                }
            }
            break;
    }
}
