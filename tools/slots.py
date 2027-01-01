#!/usr/bin/env python3
"""Run a command holding some of the threads everyone shares, all but 2, till it ends.

    bb.py queue 4-12 COMMAND...     waits in a queue, first come first served, and takes what is
                                    free then, 4 threads at least, 12 at most
    bb.py queue N COMMAND...        the same for exactly N: all wait behind it till N are free, so
                                    only for measuring speed, anything else asks for 2-N
    bb.py queue short COMMAND...    a try on one thread, stopped after 2 minutes: 2 threads are kept
                                    for these on a machine of 11 and more, a queue of their own
    bb.py queue first N COMMAND...  ahead of the queue, takes threads as they get free

SLOTS in the command becomes the number taken, as in `bbtales.py -j SLOTS`, it's in $AP_SLOTS too.
"""
import fcntl
import os
import sys
import time
from pathlib import Path

TOTAL = max(1, os.cpu_count() - 2)
SHORT = 2 if TOTAL > 8 else 0
SHORT_SECONDS = 120
DIR = Path.home() / ".cache/autopilot_ai_slots"
MARK = "AP_SLOTS"


def lock(name, wait=False):
    fd = os.open(DIR / name, os.O_CREAT | os.O_RDWR)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | (0 if wait else fcntl.LOCK_NB))
    except BlockingIOError:
        os.close(fd)
        return None
    return fd


def outsiders():
    """Battles started past the queue: each takes a thread too."""
    found, parents = set(), set()
    for p in Path("/proc").glob("[0-9]*"):
        try:
            cmd = (p / "cmdline").read_bytes()
            engine = b"release/bbtales" in cmd.split(b"\0")[0] and b"--data" in cmd
            if engine or (p / "comm").read_text().startswith("BattleBrothers"):
                if f"{MARK}=".encode() not in (p / "environ").read_bytes():
                    found.add(p.name)
                    parents.add((p / "stat").read_text().rpartition(")")[2].split()[1])
        except OSError:
            pass
    # A launch forks itself for each test and only waits for it
    return len(found - parents)


def main():
    args = sys.argv[1:]
    first = args[:1] == ["first"]
    if first:
        args = args[1:]
    size, command = (args[:1] or [""])[0], args[1:]
    short = size == "short"
    long = TOTAL - SHORT
    least, _, most = ("1" if short else size).partition("-")
    most = most or least
    if short and not SHORT:
        sys.exit("no lane for short ones on so small a machine")
    if not command or not (least.isdigit() and most.isdigit()
                           and 0 < int(least) <= int(most) <= long):
        sys.exit(__doc__)
    least, most = int(least), int(most)
    slots = range(long, TOTAL) if short else range(long)
    if short:
        command = ["timeout", str(SHORT_SECONDS), *command]
    DIR.mkdir(parents=True, exist_ok=True)
    turn = lock("first" if first else "short" if short else "queue", wait=True)
    free = []
    while True:
        free += [fd for i in slots if (fd := lock(f"slot{i}")) is not None]
        want = min(most, len(free) - (0 if short else outsiders()))
        if want >= least:
            break
        # One ahead of the queue keeps what he has got
        for fd in free[most:] if first else free:
            os.close(fd)
        free = free[:most] if first else []
        time.sleep(0.5 if first else 3)
    for fd in free[want:]:
        os.close(fd)
    # The command inherits the locks, so they live exactly as long as it does
    for fd in free[:want]:
        os.set_inheritable(fd, True)
    os.close(turn)
    # bbtales closes them as its last launches play, the next in the queue takes the threads
    os.environ["AP_SLOT_FDS"] = ",".join(
        f"{fd}={os.path.realpath(f'/proc/self/fd/{fd}')}" for fd in free[:want])
    os.environ[MARK] = str(want)
    command = [str(want) if c == "SLOTS" else c for c in command]
    os.execvp(command[0], command)


main()
