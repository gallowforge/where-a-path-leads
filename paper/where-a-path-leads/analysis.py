"""Every number of the paper, from the result files of the harness (data/), and the data of the two drawings."""
import json
import sys
from pathlib import Path

from kit.results import Results

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "data"))
sys.dont_write_bytecode = True
from functions import BESIDE, FUNCTIONS, PROMISE

D = {n: json.loads((HERE / f"data/{n}.json").read_text()) for n in ("tally", "whole", "doors", "predictions", "after", "shown", "quotes")}
T, W = D["tally"], D["whole"]
R = Results(HERE / "derived")
LANG = {f[0]: f[1] for f in FUNCTIONS + BESIDE}
NAME = {f[0]: f[3] for f in FUNCTIONS + BESIDE}
put = R.put


def total(f, key, ends=("there", "new")):
    return sum(c.get(key, 0) for k, c in T[f].items() if k.split(" | ")[0] in ends)


# ---------------------------------------------------------------- the paths
put("n.paths", W["paths"], says="paths, all sequences of one to four words of the grammar")
put("n.words", W["words"], says="words of the grammar")
put("n.length", W["length"], says="words in the longest path")
put("n.entries", W["entries"], says="files, folders and links on the generated tree, its top included")
put("n.leads", W["ends"]["there"] + W["ends"]["new"], says="paths that the kernel opens or at which it creates a file or folder")
put("n.there", W["ends"]["there"], says="paths that lead to something that exists")
put("n.new", W["ends"]["new"], says="paths at which something can be created")
put("n.nowhere", W["ends"]["nowhere"], says="paths that the kernel neither opens nor creates")
put("n.in", W["inside"], says="paths that lead into the folder")
put("n.out", W["outside"], says="paths that lead out of the folder")
put("n.new.in", total("c-realpath", "goes in", ["new"]), says="paths to a new file or folder inside the folder")
put("n.mkdir", W["made by mkdir"], says="paths at which only a folder can be made")
put("n.functions", len(FUNCTIONS), says="functions under test")
put("n.languages", len({f[1] for f in FUNCTIONS} - {"Shell"}), says="languages, the shell not counted")
put("same.all", W["all functions agree"], k=W["all functions agree"], n=W["ends"]["there"] + W["ends"]["new"], says="paths that lead somewhere and to which all functions gave the same answer")
put("answers.most", W["different answers to one path, at most"], says="different answers to one path, a refusal counted as one")
put("tiles.short", len(W["shorter"]["3"]["other than with all"]), n=W["shorter"]["3"]["tiles"], k=len(W["shorter"]["3"]["other than with all"]), says="tiles, by function and kind, that look otherwise when only paths of up to three words count")
short = {x.split(" | ")[0] for x in W["shorter"]["3"]["other than with all"]}
put("tiles.short.elsewhere", len(short - {"perl-realpath", "ruby-realdirpath"}), says="functions other than Cwd::realpath and File.realdirpath among those tiles")

# ---------------------------------------------------------------- the groups: functions whose answers are the same for every path that leads somewhere
KEY = {"python-realpath": ("all", "Follows every link, new files too", "Every link, new files too"), "perl-realpath": ("slash", "The same, but refuses “new/”", "The same, but not “new/”"),
       "c-realpath": ("exists", "Follows every link, if the file exists", "Every link, if the file exists"), "cpp-weakly_canonical": ("nothing", "Stops at a link to nothing", "Stops at a link to nothing"),
       "cs-resolvelinktarget": ("last", "Follows the last name only", "The last name only"), "go-clean": ("text", "Reads the text, not the disk", "Reads the text only")}
put("n.groups", len(W["alike"]), says="groups of functions that gave the same answer to every path that leads somewhere")
groups = {}
for g in W["alike"]:
    (key, name, brief), = [KEY[f] for f in g if f in KEY]     # exactly one name for each group, or the build stops
    groups[key] = {"ids": g, "name": name, "short": brief}
assert len(groups) == len(KEY)
for key, g in groups.items():
    f = g["ids"][0]
    assert all({x: total(i, x) for x in ("check:escape", "check:barred", "name:same", "name:refused", "answer opened: outside")} == {x: total(f, x) for x in ("check:escape", "check:barred", "name:same", "name:refused", "answer opened: outside")} for i in g["ids"])
    p = f"g.{key}."
    put(p + "n", len(g["ids"]), says=f"functions in the group: {g['name']}")
    n, out, ins = W["ends"]["there"] + W["ends"]["new"], W["outside"], W["inside"]
    for k, x, w in (("same", "name:same", n), ("alias", "name:alias", n), ("other", "name:other", n), ("refused", "name:refused", n), ("escape", "check:escape", out), ("barred", "check:barred", ins)):
        v = total(f, x)
        put(p + k, v, k=v, n=w, says=f"{g['name']}: {x}")
    v = total(f, "answer opened: outside")
    put(p + "opened", v, says=f"{g['name']}: paths that lead somewhere, called inside, whose answer when opened leads outside")
put("groups.wrong", sum(total(g["ids"][0], "check:escape") > 0 for g in groups.values()), says="groups with at least one path that leads outside and is called inside")
put("escape.share.text", total("go-clean", "check:escape") / W["outside"], unit="pct", dp=0, says="share of the paths out of the folder that the check calls inside, functions that read the text")
# the five functions that CWE-22 names (docs.toml, copied from its page)
CWE = D["quotes"]["cwe-22"]["names"]
assert D["quotes"]["cwe-22"]["found"] and len(CWE) == 5
put("cwe.n", len(CWE), says="functions that CWE-22 names; abs_path of Perl is the same function as realpath")
put("cwe.others", len(FUNCTIONS) - len(CWE), says="functions under test that CWE-22 does not name")
put("cwe.held", sum(total(f, "check:escape") == 0 for f in CWE), says="of these, functions with which no outside path was called inside")
assert {f for f in CWE if total(f, "check:escape") == 0} == {"c-realpath", "perl-realpath", "php-realpath"}
for i, k in (("java-getcanonicalpath", "java"), ("cpp-weakly_canonical", "cpp")):
    put(f"approved.{k}", sum(c.get("answer opened: outside", 0) for x, c in T[i].items() if x.startswith("nowhere")), says=f"{NAME[i]}: paths that the kernel refuses, called inside, whose answer when opened leads outside")
up = [k for k in T["cpp-weakly_canonical"] if k.split(" | ")[1] in ("link, then ..", "link through link/..")]
put("weakly.up", sum(T["cpp-weakly_canonical"][k].get("name:same", 0) for k in up), k=sum(T["cpp-weakly_canonical"][k].get("name:same", 0) for k in up), n=sum(T["cpp-weakly_canonical"][k]["n"] for k in up), says="paths with a link followed by .., in the path or in a link, for which weakly_canonical gave the kernel's place")
put("groups.exact", D["after"]["groups, a final slash counts"], says="groups if an answer with a final slash counts as another answer")
put("nothing.n", T["cpp-weakly_canonical"]["new | link to nothing"]["n"], says="paths that end at a link to nothing")
elsewhere = sum(c.get("check:escape", 0) for k, c in T["cpp-weakly_canonical"].items() if k != "new | link to nothing")
put("nothing.elsewhere", elsewhere, says="escapes of weakly_canonical and getCanonicalPath at any other kind of path")
put("never", sum(total(f[0], "never", ("there", "new", "nowhere")) for f in FUNCTIONS), says="answers that never came")
put("text.moved", sum(W["answers changed without the tree"][i] for i in groups["text"]["ids"]), says="answers of the functions that read the text which changed when the tree was not there")
put("text.said", sum(D["quotes"][i]["links"] == "none" for i in groups["text"]["ids"]), n=len(groups["text"]["ids"]), k=sum(D["quotes"][i]["links"] == "none" for i in groups["text"]["ids"]), says="functions that read the text whose documentation says so")
put("text.silent", sum(D["quotes"][i]["links"] == "silent" for i in groups["text"]["ids"]), says="functions that read the text whose documentation says nothing about links")
assert {i for i in groups["text"]["ids"] if D["quotes"][i]["links"] == "silent"} == {"cs-getfullpath", "node-resolve", "ruby-expand_path"}
put("prefix", max(total(i, "prefix escape") for i in groups["all"]["ids"]), k=max(total(i, "prefix escape") for i in groups["all"]["ids"]), n=W["outside"], says="paths out of the folder that a comparison of letters would call inside, with a function that is always right")

# which languages have a function that is right for a file that exists, and for a new one
langs = sorted({f[1] for f in FUNCTIONS})
good = {l: {"there": any(total(f[0], "check:escape", ["there"]) + total(f[0], "check:barred", ["there"]) == 0 for f in FUNCTIONS if f[1] == l),
            "new": any(D["after"]["new files, right"][f[0]] == D["after"]["new files"] for f in FUNCTIONS if f[1] == l)} for l in langs}
put("lang.new.none", sum(not v["new"] for l, v in good.items() if l != "Shell"), n=len(langs) - 1, k=sum(not v["new"] for l, v in good.items() if l != "Shell"), says="languages without a tested function that names the kernel's place for every new file")
put("n.new.files", D["after"]["new files"], says="paths at which a new file can be made")
put("java.new.right", D["after"]["new files, right"]["java-getcanonicalpath"], k=D["after"]["new files, right"]["java-getcanonicalpath"], n=D["after"]["new files"], says="of these, paths for which getCanonicalPath names the kernel's place")
assert D["after"]["new files, right"]["java-getcanonicalpath"] == D["after"]["new files, right"]["cpp-weakly_canonical"]
assert {l for l, v in good.items() if v["new"]} == {"Perl", "Python", "Ruby", "Shell"} and {l for l, v in good.items() if not v["there"]} == {"C#"}

# ---------------------------------------------------------------- Node.js 24, the openers, the recipes
put("node24.other", total("node24-realpath", "name:other", ["there"]), k=total("node24-realpath", "name:other", ["there"]), n=W["ends"]["there"], says="paths to something that exists for which fs.realpathSync of Node.js 24 names another place")
put("node24.escape", total("node24-realpath", "check:escape"), k=total("node24-realpath", "check:escape"), n=W["outside"], says="escapes with fs.realpathSync of Node.js 24")
put("node24.native", total("node24-realpath-native", "name:other") + total("node24-realpath-native", "check:escape"), says="the same two counts together for fs.realpathSync.native of Node.js 24")
for key, d in (("root", "os.Root"), ("beneath", "RESOLVE_BENEATH"), ("inroot", "RESOLVE_IN_ROOT")):
    x = D["doors"][d]
    put(f"door.{key}.left", x["left the folder"], says=f"{d}: paths at which something outside was opened")
    put(f"door.{key}.refused", x["harmless refused"], k=x["harmless refused"], n=x["harmless"], says=f"{d}: harmless paths refused")
put("door.stay.refused", sum(v for k, v in D["after"]["openers, harmless paths"].items() if k.endswith("refused | stays inside")), says="harmless paths without a step outside and without an absolute link that os.Root or RESOLVE_BENEATH refused")
put("door.leave.opened", sum(v for k, v in D["after"]["openers, harmless paths"].items() if "| opened | steps" in k), says="harmless paths with such a step or link that they opened")
rec = D["after"]["recipes"]
put("rec.n", len(rec), says="languages in which the recipe was tried")
put("rec.bad", sum(v["escape"] + v["another place"] + v["answer opened: outside"] + v["barred, file exists"] for v in rec.values()), says="escapes, other places and refused files that exist, all recipes together")
put("rec.least", min(v["barred"] for v in rec.values()), says="the same, at least")
put("hard.n", len(D["after"]["hard"]["cases"]), says="cases made by hand for Table 1 and the recipes")
assert {k for k, v in D["after"]["hard"]["failed"].items() if v} == {"java-getcanonicalpath", "cpp-weakly_canonical"}
put("rec.barred", max(v["barred"] for v in rec.values()), k=max(v["barred"] for v in rec.values()), n=total("c-realpath", "goes in", ["new"]), says="harmless new paths that the recipe refuses, at most")
put("rec.dead", max(v["barred, link to nothing"] for v in rec.values()), says="of these, links to nothing")

# ---------------------------------------------------------------- the predictions, as harness/judge.py judged them
P = D["predictions"]
put("p.held", sum(v["held"] for v in P.values()), k=sum(v["held"] for v in P.values()), n=len(P), says="predictions that held in the frozen program")
put("p1.n", P["P1"]["functions"], says="functions that follow all links by the plan's list")
put("p2.n", P["P2"]["functions"], says="functions that demand that the file exists by the plan's list")
put("p2.perl", total("perl-realpath", "goes in", ["new"]) - total("perl-realpath", "check:barred", ["new"]), says="harmless new paths that Cwd::realpath lets through")

# ---------------------------------------------------------------- Figure: the field
B = "/w/3/2/1/"
SHORT = {"c-realpath": "realpath", "cs-getfullpath": "GetFullPath", "cs-resolvelinktarget": "ResolveLinkTarget", "go-clean": "Clean", "go-evalsymlinks": "EvalSymlinks", "java-normalize": "normalize",
         "java-torealpath": "toRealPath", "java-getcanonicalpath": "getCanonicalPath", "node-realpath": "fs.realpath", "node-realpath-native": "realpath.native", "perl-realpath": "Cwd::realpath", "perl-fast_abs_path": "fast_abs_path",
         "python-normpath": "normpath", "python-realpath": "realpath", "python-realpath-strict": "realpath (strict)", "python-realpath-missing": "realpath (ALLOW_MISSING)", "python-resolve": "resolve", "python-resolve-strict": "resolve (strict)",
         "ruby-expand_path": "expand_path", "ruby-cleanpath": "cleanpath", "ruby-realpath": "File.realpath", "ruby-realdirpath": "File.realdirpath", "rust-canonicalize": "canonicalize"}


def listed(ids):
    out = {}
    for i in ids:
        s = SHORT.get(i, NAME[i])
        if LANG[i] == "Shell":
            s = s.replace(" -m -s", " -s")
        if i == "cs-resolvelinktarget":
            s += " (GetFullPath if it is no link)"
        out.setdefault(LANG[i], []).append(("★" if i in CWE else "") + s)
    return [f"{l} {', '.join(v)}".replace("realpath, realpath (ALLOW_MISSING), resolve", "realpath, resolve").replace("realpath (strict), resolve (strict)", "realpath, resolve, strict=True") for l, v in out.items()]


COLS = [("names", ["no link"], ["there | names only", "there | .."], "No link, the file is there"),
        ("link", ["a link"], ["there | link"], "A link on the way, the file is there"),
        ("link-up", ["a link,", "then up"], ["there | link, then .."], "A link and then up, by .., the file is there"),
        ("via", ["the same,", "in a link"], ["there | link through link/.."], "A link whose own text goes through a link and then up, the file is there"),
        ("new", ["no link"], ["new | names only", "new | .."], "No link, the file is new"),
        ("new-link", ["a link"], ["new | link", "new | link, then ..", "new | link through link/.."], "A link on the way, the file is new"),
        ("nothing", ["a link to", "nothing"], ["new | link to nothing"], "A link to nothing at the end")]
STATES = {"escape": {"label": "says inside, the file is outside"}, "right": {"label": "right for every path"},
          "barred": {"label": "refuses all harmless files"}, "some": {"label": "refuses a few of them"}}


def tell(p):
    """A place as a reader sees it: from the folder that holds both `base` and `base-old`."""
    p = p.rstrip("/") or "/"
    return p[len(B):] if p.startswith(B) else "(the folder above base)" if p == B.rstrip("/") else p


def tile(f, col):
    c = {}
    for k in col[2]:
        for x, v in T[f][k].items():
            c[x] = c.get(x, 0) + v
    esc, bar, ins, out = c.get("check:escape", 0), c.get("check:barred", 0), c.get("goes in", 0), c.get("goes out", 0)
    state = "escape" if esc else "right" if not bar else "barred" if bar == ins else "some"
    want = ["escape | out"] if esc else ["barred | in"] if bar else ["right | out", "right | in"]
    for w in want:
        hit = [D["shown"][f"{f} | {k} | {w}"] for k in col[2] if f"{f} | {k} | {w}" in D["shown"]]
        if hit:
            break
    e = min(hit, key=lambda x: len(x["words"]))
    path = "base/" + "/".join(e["words"])
    goes_in = w.endswith("in")
    count = (f"{esc:,} of {out:,} paths of this kind that lead outside are called inside." if esc else f"{bar:,} of {ins:,} harmless paths of this kind are refused." if bar else f"All {c['n']:,} paths of this kind are judged rightly.")
    if esc and bar:
        count += f" And {bar:,} of {ins:,} harmless ones are refused."
    says = [f"answer  {tell(e['answer'])}"] if e["answer"] else ["answer  none, it reports an error"]
    called = e["answer"] is not None and (e["answer"].rstrip("/") + "/").startswith(B + "base/")
    arrow = [f"{a} -> {b}" for a, b in e["links"].items()]
    where = "opens" if e["end"] == "there" else "creates"
    return state, {"head": path, "sub": f"{col[3]}. {count}", "said": says, "said_end": "The check says: inside" if called else "The check says: not inside",
                   "got": [*([f"links   {arrow[0]}"] + [f"        {a}" for a in arrow[1:]] if arrow else []), f"{where:<7} {tell(e['place'])}"], "got_end": "The file is inside" if goes_in else "The file is outside", "state": state}


rows, cases = [], []
for key in ("all", "slash", "exists", "nothing", "last", "text"):
    g = groups[key]
    f = g["ids"][0]
    rows.append({"name": g["name"], "short": g["short"], "functions": listed(g["ids"]), "escape": total(f, "check:escape")})
    for col in COLS:
        state, e = tile(f, col)
        cases.append(e | {"facet": g["name"]})
R.figure("field", {"stamp": "", "unit": f"Each cell: all paths of one kind, given to one group of functions. Together {W['ends']['there'] + W['ends']['new']:,} paths, of which {W['outside']:,} lead out of the folder.",
                   "star": "one of the five functions that the public list of weaknesses CWE advises (entry 22)", "kinds": [{"id": c[0], "name": c[1]} for c in COLS], "spans": [[0, 4, "The file is there"], [4, 7, "It is new"]], "rows": rows, "cases": cases, "states": STATES, "count": "escape",
                   "outside": W["outside"], "count_label": ["called inside,", "but outside:", f"of {W['outside']:,}"], "count_words": "called inside, but outside", "facet": "Group of functions", "said_label": "What the function says", "got_label": "Where the kernel goes",
                   "strong": "said", "tally": "{k} of {n} cells: a path that leads outside is called inside", "first": 3 * len(COLS) + 6,
                   "social": {"count": ["called inside,", "but outside"], "foot": f"{len(FUNCTIONS)} functions, {W['ends']['there'] + W['ends']['new']:,} paths"}})
for j, c in enumerate(COLS):
    for i, k in enumerate(("all", "slash", "exists", "nothing", "last", "text")):
        put(f"tile.{k}.{c[0].replace('-', '')}", ["right", "some", "barred", "escape"].index(cases[i * len(COLS) + j]["state"]), says="state of a tile: 0 right, 1 refuses some, 2 refuses all harmless, 3 calls an outside path inside")

# ---------------------------------------------------------------- Figure: one path, many answers
one = {k: D["shown"][f"{groups[k]['ids'][0]} | new | link to nothing | {s} | out"] for k, s in (("text", "escape"), ("nothing", "escape"), ("exists", "right"), ("all", "right"))}
assert all(e["words"] == ["dead-out"] for e in one.values()) and len({e["place"] for e in one.values()}) == 1
put("one.wrong", len(groups["text"]["ids"]) + len(groups["nothing"]["ids"]) + len(groups["last"]["ids"]) * (("escape | out") in [k.split(" | ", 3)[3] for k, e in D["shown"].items() if k.startswith("cs-resolvelinktarget | new | link to nothing") and e["words"] == ["dead-out"]]),
    says="functions that name a place inside for the link base/dead-out")
link = one["text"]["links"]["dead-out"]
R.figure("answers", {"stamp": "", "unit": "One recorded path. The file does not exist yet; the last line shows where the kernel created it.", "asked": "Where does this path lead?", "path": "base/dead-out", "link": f"a link: -> {link}",
                     "in_name": "base", "in_says": "stay in here", "out_name": "base-old", "out_says": "outside",
                     "rows": [{"name": "Reads the text", "who": "Go Clean, Node.js path.resolve, C# GetFullPath and others", "says": ["dead-out"], "ends": "in"},
                              {"name": "Looks at the disk", "who": "Java getCanonicalPath, C++ weakly_canonical", "says": ["dead-out"], "ends": "in"},
                              {"name": "Refuses", "who": "C realpath, Rust canonicalize, Go EvalSymlinks and others", "says": [], "ends": "stop"},
                              {"name": "Follows the link", "who": "Python realpath, shell realpath and others", "says": [tell(one["all"]["answer"]).split("/")[1]], "ends": "out"},
                              {"name": "The kernel", "who": "creates the file here", "says": [tell(one["all"]["place"]).split("/")[1]], "ends": "file"}]})
assert tell(one["text"]["answer"]) == tell(one["nothing"]["answer"]) == "base/dead-out" and one["exists"]["answer"] is None and one["all"]["answer"] == one["all"]["place"]
R.save()
