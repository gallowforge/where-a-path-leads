# Plan: where a path leads

**Question.** Programs ask their standard library where a path leads before they decide whether it stays inside a folder. Given the same path on the
same disk, do the libraries give the same answer, and is it the place the kernel goes to?

**Population.** Paths: every sequence of 1 to 4 words of a grammar of 16 (`harness/world.py`), 69,904 paths, on one generated tree in which every
folder holds the same names. Functions: 32 in 11 languages and the shell, chosen by the rule in `harness/functions.py`; the newest stable release of
each on 25 December 2026 (C, C++, Perl, Python, Ruby and the shell: as packaged for this Linux). Counts are counts over this grammar, not rates in programs.

**Truth.** The kernel: the path is opened, or created when it does not exist; the place is read from the file descriptor and found again by its inode.

**Measures.** (1) The answer against that place: same, another name for it, another place, refused, never came back. (2) The usual check, "is the answer the
folder or below it, name by name": *escape* = it says inside and the kernel goes outside; *barred* = it says no and the kernel stays inside. Paths that
lead nowhere cannot be opened and are counted apart. (3) `os.Root` and `openat2`, which open instead of answering. Kinds of path come from the words of
the path alone, never from an answer. A function that by its documentation works on text is measured against that, and its escapes are told apart.

**Predictions** (judged by `harness/judge.py`)
- P1. Every function whose documentation says that it follows all links names the kernel's place for every path that leads to something that exists.
  Wrong if one of them misses one such path.
- P2. With the functions that demand that the file exists, the check has no escape, and bars every harmless path to a new file. Wrong if one path speaks
  against either half.
- P3. `File.getCanonicalPath` is not alone: `weakly_canonical` has escapes too, and every escape of a function that follows all links and allows missing names
  is at a link to nothing. Wrong if `weakly_canonical` has none or if such an escape is of another kind.
- P4. `os.Root` and `openat2` with RESOLVE_BENEATH never leave the folder, and each refuses a harmless path. Wrong if one leaves it or refuses none.

**Known before.** Pilot, not counted: 20 paths of our choice (`pilot/paths.txt`) with three functions, `File.getCanonicalPath`, `os.path.realpath` and
`fs.realpathSync`, and with the openers; so the escape of the first at a link to nothing was seen, and that the openers kept to the folder there. The kernel's
answers to all paths were computed once to test the grammar. We knew the documentation of most functions, public reports on Node.js
(nodejs/node 60295, 65457) and on links to nothing in Java. All other functions were not run on any path.

**Exclusions.** None. A path at which only a folder can be made is not put to the openers' count. Beside the 32 stands `fs.realpathSync` of the newest Node.js 24.

**Analysis.** Counts only: no sampling, so no intervals. The tiles are drawn again from paths of up to 1, 2 and 3 words. Every function is asked once more where the tree
does not exist: a function that works on the text gives the same answers. Tests with planted answers, one without any fault, pass before the run.

**Stop.** An opener that leaves its folder is a possible vulnerability: that part stops, goes to `security-hold/`, and is told to the coordinating thread.
