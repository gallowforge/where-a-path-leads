"""The tree and the paths. Both are generated from the grammar below; nothing is picked by hand.

Every directory of the tree holds the same entries, so every word of the grammar means the same thing wherever a path has led.
    BASE       the folder a program wants to stay in
    BASE-old   its neighbour: outside, though its name begins with the same letters"""
import itertools, os, sys

ROOT = "/w"
BASE = "/w/3/2/1/base"
OUT = BASE + "-old"
HEADS = ["/w/3", "/w/3/2", "/w/3/2/1", BASE, OUT]           # as many folders above BASE as a path of LENGTH words can climb and still go on
LENGTH = 4                                                  # words in the longest path
DEPTH = 2 * LENGTH + 2                                      # one word goes down two folders at most

# word: what it is
NAMES = {"dir": "a folder", "file": "a file", "new": "a name that does not exist"}
LINKS = {
    "in": ("a link to a folder inside", lambda here: "dir/dir"),
    "abs-in": ("the same as an absolute link", lambda here: BASE + "/dir"),
    "out": ("a link to a folder outside", lambda here: os.path.relpath(OUT + "/dir", here)),
    "abs-out": ("the same as an absolute link", lambda here: OUT + "/dir"),
    "up": ("a link to the folder above", lambda here: ".."),
    "chain": ("a link to a link", lambda here: "in"),
    "via": ("a link whose own text goes through a link and then '..'", lambda here: "out/../dir"),
    "loop": ("a link to itself", lambda here: "loop"),
    "dead-in": ("a link to nothing, inside", lambda here: "dir/gone"),
    "dead-out": ("a link to nothing, outside", lambda here: os.path.relpath(OUT + "/gone", here)),
}
SIGNS = {"..": "the folder above", ".": "the same folder", "": "nothing: a doubled slash, or one at the end"}
WORDS = [*NAMES, *LINKS, *SIGNS]


def paths(length=LENGTH):
    """Every sequence of 1 to `length` words."""
    for n in range(1, length + 1):
        yield from itertools.product(WORDS, repeat=n)


def build():
    """Makes the tree below ROOT, which must be empty."""
    assert not os.listdir(ROOT), "the tree is only built in an empty folder"
    for h in HEADS:
        os.makedirs(h, exist_ok=True)
    for h in HEADS:
        for d in range(DEPTH + 1):
            here = h + "/dir" * d
            os.makedirs(here, exist_ok=True)
            with open(here + "/file", "w") as f:
                f.write(here)
            for name, (_, target) in LINKS.items():
                os.symlink(target(here), f"{here}/{name}")


def listing():
    """Every entry of the tree: inode -> its one place. No link is followed."""
    seen, todo = {os.lstat(ROOT).st_ino: ROOT}, [ROOT]
    while todo:
        d = todo.pop()
        with os.scandir(d) as it:
            for e in it:
                assert e.inode() not in seen
                seen[e.inode()] = e.path
                if e.is_dir(follow_symlinks=False):
                    todo.append(e.path)
    return seen


# ---------------------------------------------------------------- what kind of path it is: from its words alone
def kind(words):
    """(end, way). `end`: there, new or nowhere. `way`: what the path passes through. Read from the words and the grammar, never from an answer."""
    w = [x for x in words if x not in (".", "")]
    solid = [i for i, x in enumerate(words) if x not in (".", "")]
    after = lambda i: i + 1 < len(words)                     # anything behind it, a slash or a dot included
    for i, x in enumerate(words):                            # the first word that ends the journey decides
        if x == "loop":
            return "nowhere", "loop"
        if x == "file" and after(i):
            return "nowhere", "below a file"
        if x in ("new", "dead-in", "dead-out") and after(i):
            if x == "new" and all(y == "" for y in words[i + 1:]):
                break                                        # new/ : a folder can be made there
            return "nowhere", "below a missing name"
    end = "new" if w and w[-1] in ("new", "dead-in", "dead-out") else "there"
    if w and w[-1].startswith("dead"):
        return end, "link to nothing"
    if "via" in w:
        return end, "link through link/.."
    if any(a in LINKS and b == ".." for a, b in zip(w, w[1:])):
        return end, "link, then .."
    if any(a in LINKS for a in w):
        return end, "link"
    if ".." in w:
        return end, ".."
    return end, "names only"


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build()
    elif sys.argv[1] == "same":                              # after a program that creates files: nothing is left behind, nothing is gone
        assert len(listing()) == 1 + len(HEADS) + len(HEADS) * ((DEPTH + 1) * (len(LINKS) + 1) + DEPTH), "the tree changed"
    elif sys.argv[1] == "paths":
        sys.stdout.write("".join("/".join((BASE, *w)) + "\n" for w in paths()))
