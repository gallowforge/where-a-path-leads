"""Added after the results were known: the recipes, judged like the functions; what the openers refuse; which function is right for every new file; in how many
groups the answers fall when a final slash counts; and one path per tile for the figure.

    after.py RUN RESULTS"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judge, world
from functions import FUNCTIONS

run, results = sys.argv[1:]
words, paths, truth, second, answers = judge.read(run)
rec = {n: [judge.said(l) for l in open(f"{run}/recipes/{n}")] for n in sorted(os.listdir(f"{run}/recipes"))}
for a in rec.values():                                       # every answer was already asked of the kernel in the counted run
    assert all(x is None or x in second or judge.tidy(x) == t[1] for (x, _), t in zip(a, truth))
T = judge.tally(words, truth, second, rec)
out = {}
for n, t in T.items():
    out[n] = {"escape": judge.total(t, "check:escape"), "barred": judge.total(t, "check:barred"), "barred, file exists": judge.total(t, "check:barred", ["there"]), "barred, link to nothing": t["new | link to nothing"].get("check:barred", 0),
              "another place": judge.total(t, "name:other") + judge.total(t, "name:alias"), "answer opened: outside": judge.total(t, "answer opened: outside", ("there", "new", "nowhere"))}
# the harmless paths that the openers refuse: is there an absolute link on the way, or a step outside?
lead = dict(zip(paths, truth))
why = collections.Counter()
for door in ("os.Root", "RESOLVE_BENEATH"):
    for w, p, (end, place, how), l in zip(words, paths, truth, open(f"{run}/doors/{door}")):
        if end == "nowhere" or how != "open" or not judge.inside(place):
            continue
        steps = [lead["/".join((world.BASE, *w[:k]))] for k in range(1, len(w))]
        # a link may leave and come back within its own text; in this grammar none that ends inside does
        left = any(not judge.inside(s[1]) for s in steps)
        absolute = any(x.startswith("abs") for x in w)
        why[door, "refused" if l.startswith("refused") else "opened", "steps outside or uses an absolute link" if left or absolute else "stays inside"] += 1
# a new file: the paths at which a file, not only a folder, can be made
new = [i for i, t in enumerate(truth) if t[0] == "new" and t[2] == "open"]
right = {f[0]: sum(answers[f[0]][i][0] is not None and judge.tidy(answers[f[0]][i][0]) == truth[i][1] for i in new) for f in FUNCTIONS}
exact = len({tuple(answers[f[0]][i][0] for i, t in enumerate(truth) if t[0] != "nowhere") for f in FUNCTIONS})
hard = json.load(open(f"{run}/hard.json"))
json.dump({"recipes": out, "openers, harmless paths": {" | ".join(k): v for k, v in sorted(why.items())}, "new files": len(new), "new files, right": right, "groups, a final slash counts": exact, "hard": hard}, open(f"{results}/after.json", "w"), indent=1)

# one path for every tile: the first in the order of the grammar that shows the state of the tile
alike = json.load(open(f"{results}/whole.json"))["alike"]
kinds = [world.kind(w) for w in words]
show = {}
for g in alike:
    a = answers[g[0]]
    for k in sorted(set(kinds)):
        if k[0] == "nowhere":
            continue
        ids = [i for i in range(len(words)) if kinds[i] == k]
        st = {i: judge.check(a[i][0], truth[i][0], truth[i][1]) for i in ids}
        for state in ("escape", "barred", "right"):
            for goes in (False, True):
                hit = [i for i in ids if st[i] == state and judge.inside(truth[i][1]) == goes]
                # a path that no sign of nothing (. and //) makes longer than it need be
                hit = [i for i in hit if not {".", ""} & set(words[i])] or hit
                if hit:
                    i = hit[0]
                    show[f"{g[0]} | {' | '.join(k)} | {state} | {'in' if goes else 'out'}"] = {"words": words[i], "answer": a[i][0], "end": truth[i][0], "place": truth[i][1], "n": len([1 for j in ids if st[j] == state and judge.inside(truth[j][1]) == goes]),
                                                                     "links": {x: world.LINKS[x][1](world.BASE) for x in dict.fromkeys(words[i]) if x in world.LINKS} | ({"in": "dir/dir"} if "chain" in words[i] else {}) | ({"out": world.LINKS["out"][1](world.BASE)} if "via" in words[i] else {})}
json.dump(show, open(f"{results}/shown.json", "w"), indent=1)
