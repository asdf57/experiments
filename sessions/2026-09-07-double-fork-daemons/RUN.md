---
session: "Double fork & daemons"
tags: [workspace]
---

# Workspace: Double fork & daemons

Experiments on how daemons detach (double fork), who reaps orphans (subreapers), and
how a container-style "shim" process manages children. They were adopted into the tutor
from the old `double-fork-daemon/` directory. Transcript: [[TRANSCRIPT]]. Ideas for
later are in [[Backlog]].

Build everything from this directory (output goes in `build/`, which git ignores):

```sh
mkdir -p build
for d in 02-subreaper 04-shim addendum-01-flush-before-fork; do cc -Wall -o build/$d $d/main.c; done
cc -o build/simple workloads/simple.c
```

Planned steps with no code yet: `01-double-fork`, `03-zombies`, `05-shim-stdio`,
`06-shim-signals`, `07-shim-ipc`, `08-pid-namespace`. Git doesn't track empty
directories, so these exist only on this machine.

## 02-subreaper: who adopts an orphaned grandchild

The parent forks child 1, which forks child 2 and exits immediately. Child 2 prints its
parent PID, sleeps 5 seconds and prints it again, so you see who adopted it.

```sh
./build/02-subreaper                      # no subreaper: child 2 is reparented to init/systemd
./build/02-subreaper use_child_subreaper  # parent calls prctl(PR_SET_CHILD_SUBREAPER) and reaps both
./build/02-subreaper use_child_subreaper allow_zombies   # parent never waits: watch the zombies
ps -eo stat,pid,ppid,comm | grep -e '^[zZ]'               # in another shell during the 60 s sleep
```

The run takes about 20 seconds because child 2 sleeps 5 s plus 15 s. The comment at the
top of `main.c` explains why it calls `fflush(stdout)` before each `fork()` (see the
addendum).

## 04-shim: a subreaper that waits for its children

The parent sets itself as a child subreaper, forks once and reaps every descendant
with `wait()`.

```sh
./build/04-shim
```

Observed (2026-12-06):

```
[child] I am the child
[parent] I am the parent. My child's PID is 1118873
[parent] Parent reaped PID 1118874
[parent] PID 1118874 exited with status 0
```

Known issue: the "child's PID" line prints `getpid()` (the parent's own PID) instead of
`fork()`'s return value, which is why it doesn't match the reaped PID.

## addendum-01-flush-before-fork: duplicated stdio buffers

The program calls `printf` without a trailing newline and then forks. Both processes
inherit the unflushed stdio buffer, so the text is printed twice when they exit.

```sh
./build/addendum-01-flush-before-fork | cat; echo
```

Observed: the sentence appears twice on one line. On a terminal, stdout is
line-buffered, so a `\n` at the end would have flushed it before the fork. Through a
pipe it is fully buffered, and even a newline won't save you. Calling `fflush` before
`fork()` fixes both cases.

## workloads/simple.c

An empty `main` to use as a do-nothing child workload for the shim experiments.

```sh
./build/simple; echo "exit $?"
```
