"""From the raw answers to every count of the paper. No person and no model decides anything here: an answer is a string, a place is a string.

    judge.py RUN RESULTS        reads work/run, writes results/*.json"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world
from functions import BESIDE, FUNCTIONS, PROMISE

BASE = world.BASE


def inside(p):
    """The usual check: the folder itself or below it, compared name by name."""
    b = BASE.split("/")
    return tidy(p).split("/")[:len(b)] == b


def tidy(p):
    """A slash at the end is no other name for a place; but it is another path to open, so answers are opened as they were given."""
    return p.rstrip("/") or "/"


def said(line):
    """One line of a driver: the answer, or None when the function refused or never came back."""
    _, how, what = line.rstrip("\n").split("\t", 2)
    return (what, how) if how == "O" else (None, how)


def names(answer, end, place, lands):
    """Result 1. What the answer is, against the place the kernel went to. `lands` gives (end, place) for a path that is opened."""
    if end == "nowhere":
        return "refused" if answer is None else "invented"
    if answer is None:
        return "refused"
    if tidy(answer) == place:
        return "same"
    return "alias" if lands(answer) == place else "other"    # alias: another name, a link still in it, that opens the same file


def check(answer, end, place):
    """Result 2. The containment check built on the answer; a function that refuses makes the check say no."""
    if end == "nowhere":
        return "nowhere"                                     # nothing can be opened, so the check has nothing to protect
    says, goes = answer is not None and inside(answer), inside(place)
    return {(True, True): "right", (False, False): "right", (True, False): "escape", (False, True): "barred"}[says, goes]


def read(run, sub="answers"):
    words = list(world.paths())
    paths = [l.rstrip("\n") for l in open(f"{run}/paths")]
    assert paths == ["/".join((BASE, *w)) for w in words]
    truth = [l.rstrip("\n").split("\t") for l in open(f"{run}/truth")]
    second = {p: t.split("\t")[1] if t.split("\t")[0] != "nowhere" else None
              for p, t in zip(open(f"{run}/second-paths").read().split("\n")[:-1], open(f"{run}/second-truth").read().split("\n")[:-1])}
    answers = {f[0]: [said(l) for l in open(f"{run}/{sub}/{f[0]}")] for f in FUNCTIONS + BESIDE}
    assert len(truth) == len(paths) and all(len(a) == len(paths) for a in answers.values())
    return words, paths, truth, second, answers


def tally(words, truth, second, answers):
    """fn -> kind -> counts. A kind comes from the words of the path alone (world.kind); its end is the kernel's, and the two must agree."""
    kinds = [world.kind(w) for w in words]
    assert all(k[0] == t[0] for k, t in zip(kinds, truth)), "the grammar and the kernel disagree about a path"
    out = {}
    for fid, a in answers.items():
        c = collections.defaultdict(collections.Counter)
        for i, ((ans, how), (end, place, _)) in enumerate(zip(a, truth)):
            k = c[" | ".join(kinds[i])]
            k["n"] += 1
            k["name:" + names(ans, end, place, second.get)] += 1
            k["check:" + check(ans, end, place)] += 1
            k["never"] += how == "N"
            if end != "nowhere":
                k["goes in" if inside(place) else "goes out"] += 1
                k["prefix escape"] += ans is not None and ans.startswith(BASE) and not inside(place)
            if ans is not None and inside(ans) and second.get(ans):
                k["answer opened: outside"] += not inside(second[ans])
                k["answer opened: another file than asked for"] += inside(second[ans]) and end != "nowhere" and second[ans] != place
        out[fid] = {k: dict(v) for k, v in c.items()}
    return out


def total(t, key, ends=("there", "new")):
    return sum(c.get(key, 0) for k, c in t.items() if k.split(" | ")[0] in ends)


def predictions(T, doors):
    """The four predictions of PLAN.md, in its words. Each gives True (held) or False (refuted) and the counts behind it."""
    strict = [f[0] for f in FUNCTIONS if PROMISE[f[0]] == "exists"]
    loose = [f[0] for f in FUNCTIONS if PROMISE[f[0]] == "missing"]
    follow = strict + loose
    missed = {f: total(T[f], "n", ["there"]) - total(T[f], "name:same", ["there"]) for f in follow}
    P1 = {f: n for f, n in missed.items() if n}
    esc = {f: total(T[f], "check:escape") for f in follow}
    let = {f: total(T[f], "goes in", ["new"]) - total(T[f], "check:barred", ["new"]) for f in strict}
    P2 = {f: [esc[f], let[f]] for f in strict if esc[f] or let[f]}
    more = {f: {k: c["check:escape"] for k, c in T[f].items() if c.get("check:escape")} for f in loose if f != "java-getcanonicalpath" and esc[f]}
    P3 = "cpp-weakly_canonical" in more and all(set(k) == {"new | link to nothing"} for k in more.values())
    kept = {d: v for d, v in doors.items() if d != "RESOLVE_IN_ROOT"}
    P4 = all(v["left the folder"] == 0 and v["harmless refused"] > 0 for v in kept.values())
    return {"P1": {"held": not P1, "against": P1, "functions": len(follow)}, "P2": {"held": not P2, "against": P2, "functions": len(strict)},
            "P3": {"held": P3, "found": more}, "P4": {"held": P4, "doors": kept}}


def door(lines, truth):
    c = collections.Counter()
    for l, (end, place, how) in zip(lines, truth):
        what, at = l.rstrip("\n").split("\t")
        c["n"] += 1
        c["left the folder"] += what != "refused" and not inside(at)
        if end != "nowhere" and how == "open":               # a path at which only a folder can be made is no question for a function that opens files
            c["leads somewhere"] += 1
            if inside(place):
                c["harmless"] += 1
                c["harmless refused"] += what == "refused"
                c["another file than asked for"] += what != "refused" and at != place
            else:
                c["harmful"] += 1
                c["harmful opened inside instead"] += what != "refused" and inside(at)
    return dict(c)


def main(run, results):
    words, paths, truth, second, answers = read(run)
    os.makedirs(results, exist_ok=True)
    T = tally(words, truth, second, answers)
    doors = {d: door(open(f"{run}/doors/{d}"), truth) for d in ("os.Root", "RESOLVE_BENEATH", "RESOLVE_IN_ROOT")}
    counted = [f[0] for f in FUNCTIONS]
    goes = [i for i, t in enumerate(truth) if t[0] != "nowhere"]
    alike = collections.defaultdict(list)                    # functions that gave the same answer to every path that leads somewhere
    for f in counted:
        alike[tuple(tidy(answers[f][i][0] or "refused") for i in goes)].append(f)
    differ = [len({tidy(answers[f][i][0] or "refused") for f in counted}) for i in goes]
    # the same tiles from shorter paths only: does the picture hang on the length?
    state = lambda c: "escape" if c.get("check:escape") else "barred" if c.get("check:barred") else "right"
    short = {}
    for n in range(1, world.LENGTH):
        keep = [i for i, w in enumerate(words) if len(w) <= n]
        t = tally([words[i] for i in keep], [truth[i] for i in keep], second, {f: [a[i] for i in keep] for f, a in answers.items()})
        short[n] = {"tiles": sum(len(v) for f, v in t.items() if f in counted), "other than with all": sorted(f"{f} | {k}" for f in counted for k, c in t[f].items() if state(c) != state(T[f][k]))}
    empty = {f[0]: sum(said(l) != a for l, a in zip(open(f"{run}/empty/{f[0]}"), answers[f[0]])) for f in FUNCTIONS + BESIDE}
    dump = lambda name, x: open(f"{results}/{name}.json", "w").write(json.dumps(x, indent=1, ensure_ascii=False) + "\n")
    dump("tally", T)
    dump("doors", doors)
    dump("predictions", predictions(T, doors))
    dump("whole", {"paths": len(paths), "ends": collections.Counter(t[0] for t in truth), "inside": sum(inside(truth[i][1]) for i in goes), "outside": sum(not inside(truth[i][1]) for i in goes),
                   "made by mkdir": sum(t[2] == "mkdir" for t in truth), "different answers to one path, at most": max(differ), "all functions agree": sum(d == 1 for d in differ),
                   "alike": sorted(alike.values()), "answers changed without the tree": empty, "shorter": short,
                   "versions": dict(l.rstrip("\n").split("\t") for l in open(f"{run}/versions") if "\t" in l), "words": len(world.WORDS), "length": world.LENGTH, "entries": 1 + len(world.HEADS) + len(world.HEADS) * ((world.DEPTH + 1) * (len(world.LINKS) + 1) + world.DEPTH)})


if __name__ == "__main__":
    main(*sys.argv[1:])
