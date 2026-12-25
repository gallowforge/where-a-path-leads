"""Where a path really leads. Only the kernel is asked: open the path, or create it when it does not exist yet, then find the inode in
the tree. No library function that works on paths is used here.

    kernel.py < paths > truth        one line for each path:  end TAB place-or-errno TAB how
end: there (it opened), new (it did not exist and could be created: `how` says by open or by mkdir), nowhere (neither)"""
import errno, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world


def settle(fd, seen):
    """Two witnesses for the place: the name the kernel gives for the open file, and the search of the tree for its inode."""
    ino = os.fstat(fd).st_ino
    by_fd = os.readlink(f"/proc/self/fd/{fd}")
    os.close(fd)
    if ino not in seen:
        assert by_fd == "/", by_fd                           # only the root of the sandbox lies above the tree
        return "/"
    assert seen[ino] == by_fd, (seen[ino], by_fd)
    return by_fd


def leads(path, seen):
    try:
        return "there", settle(os.open(path, os.O_PATH | os.O_CLOEXEC), seen), "open"
    except OSError as e:
        why = e.errno
    if why != errno.ENOENT:
        return "nowhere", errno.errorcode[why], ""
    try:
        fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_CLOEXEC, 0o600)
        place = settle(fd, world.listing())
        os.unlink(place)
        return "new", place, "open"
    except OSError as e:
        why = e.errno
    try:
        os.mkdir(path)
    except OSError:
        return "nowhere", errno.errorcode[why], ""
    place = settle(os.open(path, os.O_PATH | os.O_CLOEXEC), world.listing())
    os.rmdir(place)
    return "new", place, "mkdir"


if __name__ == "__main__":
    seen = world.listing()
    for line in sys.stdin:
        print(*leads(line.rstrip("\n"), seen), sep="\t")
    assert world.listing().keys() == seen.keys(), "the tree changed"
