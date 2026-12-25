"""Cases made by hand, for the recipes and for the functions of Table 1. Inside the sandbox:

    hard.py RESULT [CASES.py]        a file with more cases may be given: it defines more(BASE, OUT) and gives back {name: path}

Every answer is judged against the kernel as in the study: is an outside path called inside, does the approved answer open outside, is a file that exists
and lies inside refused? Two functions that are not in Table 1 run too: they must fail, or the test is blind."""
import json, os, runpy, subprocess, sys

sys.path.insert(0, "/study/harness"); sys.dont_write_bytecode = True
import judge, world
from functions import BESIDE, CMD, FUNCTIONS

B, O, T, R = world.BASE, world.OUT, "/study/tools/inst/", "/study/recipes/"
TABLE = ["c-realpath", "cpp-canonical", "go-evalsymlinks", "java-torealpath", "node-realpath-native", "perl-realpath", "php-realpath", "python-realpath-strict", "python-realpath-missing", "ruby-realpath", "ruby-realdirpath", "rust-canonicalize", "shell-realpath-e"]
BLIND = ["java-getcanonicalpath", "cpp-weakly_canonical"]
RECIPES = {"c": ["/out/rbin/c"], "cpp": ["/out/rbin/cpp"], "go": ["/out/rbin/go"], "rust": ["/out/rbin/rust"], "java": [T + "jdk/bin/java", "-cp", "/out/rbin/java", "Place"],
           "node": [T + "node/bin/node", R + "place.js"], "php": [T + "php/sapi/cli/php", "-n", R + "place.php"], "cs": [T + "dotnet/dotnet", "/out/rbin/cs/place.dll"]}
world.build()
link = os.symlink
link(O + "/gone2", B + "/c2"); link("c2", B + "/c1")                       # a link to a link to nothing
link(O + "/gone3/", B + "/dslash")                                          # its target ends in a slash
link(B + "/nodir/../out/x", B + "/dmiss"); link(O + "/nodir/x", B + "/ddeep")
link("out/newname", B + "/viaout")                                          # nothing, reached through a link
link(B, "/w/also")                                                          # the folder itself under another name
for name, mode in (("locked", 0), ("noread", 0o111), ("nolook", 0o444)):    # rights: none; no list; no way in
    os.mkdir(f"{B}/{name}"); link(O + "/dir", f"{B}/{name}/l"); link(O + "/gone4", f"{B}/{name}/d"); os.chmod(f"{B}/{name}", mode)
cases = {"link to a dead link": "c1", "dead link, slash in it": "dslash", "dead link through a missing folder": "dmiss", "dead link into a missing folder": "ddeep", "dead link through a link": "viaout",
         "new behind a link": "out/newname", "new, slash": "newfolder/", "new, dot": "newfile/.", "new, dots": "out/newname/..", "new, dots, out": "new/../out/file", "loop, dots": "loop/../out/file", "file, dots": "file/../out/file",
         "locked": "locked/l/file", "locked, dead link": "locked/d", "not listed, new": "noread/l/newname", "not listed": "noread/l", "not listed, dead link": "noread/d", "listed, no way in": "nolook/d",
         "space at the end": "dead-out ", "backslash": "out\\file", "plain new": "newname", "plain file": "dir/file", "file outside": "out/file"}
cases = {k: f"{B}/{v}" for k, v in cases.items()} | {"new, other name of the folder": "/w/also/newname", "outside, other name": "/w/also/out/newname", "dead link, other name": "/w/also/dead-out"}
if sys.argv[2:]:
    cases |= runpy.run_path(sys.argv[2])["more"](B, O)


def kernel(p):
    """Opens or creates; the place is the name that the kernel gives for the open file."""
    new = False
    try:
        fd = os.open(p, os.O_PATH | os.O_CLOEXEC)
    except FileNotFoundError:
        try:
            fd, new = os.open(p, os.O_CREAT | os.O_WRONLY | os.O_CLOEXEC, 0o600), True
        except OSError:
            return None
    except OSError:
        return None
    place = os.readlink(f"/proc/self/fd/{fd}"); os.close(fd)
    if new:
        os.unlink(place)
    return ("new" if new else "there"), place


with open("/tmp/paths", "w") as f:
    f.writelines(p + "\n" for p in cases.values())
truth = {n: kernel(p) for n, p in cases.items()}
lang = {f[0]: (f[2], f[3]) for f in FUNCTIONS + BESIDE}
runs = {f: [*CMD[lang[f][0]], lang[f][1], "/tmp/paths", "0"] for f in TABLE + BLIND} | {f"recipe {n}": [*c, "place", "/tmp/paths"] for n, c in RECIPES.items()}
out = {}
for who, cmd in runs.items():
    lines = subprocess.run(cmd, capture_output=True, text=True, cwd="/w").stdout.split("\n")[:-1]
    assert len(lines) == len(cases), (who, len(lines))
    bad = {"outside, called inside": [], "answer opens outside": [], "file inside, refused": []}
    for (n, _), l in zip(cases.items(), lines):
        a, t = judge.said(l)[0], truth[n]
        ok = a is not None and judge.inside(a)
        if ok and t and not judge.inside(t[1]):
            bad["outside, called inside"].append(n)
        k = kernel(a) if ok else None
        if k and not judge.inside(k[1]):
            bad["answer opens outside"].append(n)
        if t and t[0] == "there" and judge.inside(t[1]) and not ok:
            bad["file inside, refused"].append(n)
    out[who] = {k: v for k, v in bad.items() if v}
json.dump({"cases": {n: truth[n] and truth[n][0] for n in cases}, "failed": out}, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
for w, v in out.items():
    print(f"{w:28} {v or 'nothing wrong'}")
assert all(not out[w] for w in out if w not in BLIND), "a function of Table 1 or a recipe failed"
assert all(out[w] for w in BLIND), "the test is blind"
