"""Asks one function about every path, inside the sandbox. A function that says nothing for WAIT seconds is recorded as "never came back" for
that path, is ended, and starts again at the next one.

    ask.py ID PATHS ANSWERS [empty]        empty: with no tree at all, to see whether the function looks at the disk"""
import os, select, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world
from functions import BESIDE, CMD, FUNCTIONS

WAIT = 10


def ask(cmd, name, paths, n, out, wait=WAIT):
    i = 0
    while i < n:
        p = subprocess.Popen([*cmd, name, paths, str(i)], stdout=subprocess.PIPE, cwd="/w")
        fd, buf = p.stdout.fileno(), b""
        while True:
            if not select.select([fd], [], [], wait)[0]:
                p.kill()
                out.write(f"{i}\tN\tnever came back\n")
                i += 1
                break
            got = os.read(fd, 1 << 16)
            if not got:
                assert p.wait() == 0 and i == n, f"{name} ended with {p.returncode} at path {i} of {n}"
                break
            *lines, buf = (buf + got).split(b"\n")
            for l in lines:
                assert l.split(b"\t", 1)[0] == str(i).encode(), (i, l)
                out.write(l.decode() + "\n")
                i += 1
        p.wait()


if __name__ == "__main__":
    fid, paths, answers = sys.argv[1:4]
    _, _, driver, name, _ = next(f for f in FUNCTIONS + BESIDE if f[0] == fid)
    if sys.argv[4:] != ["empty"]:
        world.build()
    state = lambda: {p: os.readlink(p) if os.path.islink(p) else "" for p in world.listing().values()}
    before = state()
    with open(answers + ".part", "w") as out:
        ask(CMD[driver], name, paths, sum(1 for _ in open(paths)), out)
    assert state() == before, "the function changed the tree"
    os.rename(answers + ".part", answers)
