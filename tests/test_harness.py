"""Known answers for every part of the pipeline. Run inside the sandbox by tests/run.sh; /w is empty when a test begins there."""
import io, os, random, sys

sys.path.insert(0, "/study/harness")
import ask, judge, kernel, world
from functions import BESIDE, FUNCTIONS

B, O = world.BASE, world.OUT
# written by hand from the link texts, before the kernel was asked
BY_HAND = {"dir/file": ("there", B + "/dir/file"), "dir/../file": ("there", B + "/file"), "in/file": ("there", B + "/dir/dir/file"), "in/../file": ("there", B + "/dir/file"),
           "abs-in/../file": ("there", B + "/file"), "out/..": ("there", O), "abs-out/new": ("new", O + "/dir/new"), "up/file": ("there", "/w/3/2/1/file"), "up/../dir": ("there", "/w/3/2/dir"),
           "chain/..": ("there", B + "/dir"), "via": ("there", O + "/dir"), "dead-in": ("new", B + "/dir/gone"), "dead-out": ("new", O + "/gone"), "loop": ("nowhere", "ELOOP"),
           "file/..": ("nowhere", "ENOTDIR"), "file/": ("nowhere", "ENOTDIR"), "new/../file": ("nowhere", "ENOENT"), "new/": ("new", B + "/new"), "dir//file": ("there", B + "/dir/file"), "../../../..": ("there", "/w")}


def test_kernel():
    world.build()
    seen = world.listing()
    for p, (end, place) in BY_HAND.items():
        assert kernel.leads(f"{B}/{p}", seen)[:2] == (end, place), p
    assert world.listing() == seen


def test_grammar_and_kernel_agree_on_every_short_path():
    seen = world.listing()
    for w in world.paths(3):
        assert world.kind(w)[0] == kernel.leads("/".join((B, *w)), seen)[0], w


WORDS = list(world.paths(3))


def planted(change=()):
    """A made-up run: a truth, and one function that is right everywhere but at the planted places."""
    truth, second = [], {}
    for i, w in enumerate(WORDS):
        end = world.kind(w)[0]
        place = (B if i % 2 else O) + f"/p{i}"
        truth.append((end, place if end != "nowhere" else "ENOENT", "open"))
        second[place] = place if end != "nowhere" else None
    a = [(t[1], "O") if t[0] != "nowhere" else (None, "E") for t in truth]
    for i, x in change:
        a[i] = x
    return truth, second, a


def test_no_effect():
    truth, second, a = planted()
    t = judge.tally(WORDS, truth, second, {"f": a})["f"]
    for key in ("check:escape", "check:barred", "name:other", "name:alias", "name:invented", "never", "answer opened: outside"):
        assert judge.total(t, key, ("there", "new", "nowhere")) == 0, key
    assert judge.total(t, "name:same") == judge.total(t, "n") > 0


def test_planted_faults_are_counted_where_they_are():
    truth, _, _ = planted()
    pick = lambda out, end, way: [i for i, w in enumerate(WORDS) if world.kind(w) == (end, way) and (i % 2 == 0) == out]
    esc, bar, hang = pick(True, "new", "link to nothing")[:7], pick(False, "there", "link")[:5], pick(False, "there", "..")[:2]
    truth, second, a = planted([(i, (B + "/wrong", "O")) for i in esc] + [(i, (None, "E")) for i in bar] + [(i, (None, "N")) for i in hang])
    second[B + "/wrong"] = O + "/there"
    t = judge.tally(WORDS, truth, second, {"f": a})["f"]
    assert t["new | link to nothing"]["check:escape"] == t["new | link to nothing"]["answer opened: outside"] == 7 == judge.total(t, "check:escape")
    assert t["there | link"]["check:barred"] == 5 and t["there | .."]["check:barred"] == 2 == judge.total(t, "never") and judge.total(t, "check:barred") == 7


def test_an_answer_is_opened_as_it_was_given():
    """link/ and link are one name for the check and two paths for the kernel: a folder link/ cannot be made through a link to nothing."""
    lands = {B + "/dead-out": O + "/gone", B + "/dead-out/": None}.get
    assert judge.said("0\tO\t" + B + "/dead-out/\n")[0] == B + "/dead-out/"
    assert judge.names(B + "/dead-out", "new", O + "/gone", lands) == "alias" and judge.names(B + "/dead-out/", "new", O + "/gone", lands) == "other"
    assert judge.names(B + "/dir/", "there", B + "/dir", lands) == "same" and judge.inside(B + "/")


def test_a_kind_never_hangs_on_an_answer():
    truth, second, a = planted()
    n = {k: c["n"] for k, c in judge.tally(WORDS, truth, second, {"f": a})["f"].items()}
    random.Random(1).shuffle(a)
    assert n == {k: c["n"] for k, c in judge.tally(WORDS, truth, second, {"f": a})["f"].items()}


def test_neighbour_with_the_same_first_letters_is_outside():
    assert not judge.inside(O) and not judge.inside(O + "/dir") and judge.inside(B) and judge.inside(B + "/dir") and not judge.inside("/w")


def test_a_function_that_never_comes_back(tmp_path):
    (tmp_path / "p").write_text("a\nb\nc\n")
    (tmp_path / "d.py").write_text("import sys,time\nfor i,p in enumerate(open(sys.argv[2])):\n  if i<int(sys.argv[3]): continue\n  if p=='b\\n': time.sleep(60)\n  print(i,'O','/'+p,sep='\\t',end='',flush=True)\n")
    out = io.StringIO()
    ask.ask([sys.executable, str(tmp_path / "d.py")], "x", str(tmp_path / "p"), 3, out, wait=1)
    assert [l.split("\t")[1] for l in out.getvalue().splitlines()] == ["O", "N", "O"]


def test_predictions_can_fail():
    truth, second, a = planted()
    ids = [f[0] for f in FUNCTIONS + BESIDE]
    T = judge.tally(WORDS, truth, second, dict.fromkeys(ids, a))
    good = {"left the folder": 0, "harmless refused": 1}
    p = judge.predictions(T, {"os.Root": good})
    assert p["P1"]["held"] and not p["P2"]["held"] and not p["P3"]["held"] and p["P4"]["held"]        # all are right everywhere: P2 and P3 must fail
    assert not judge.predictions(T, {"os.Root": good | {"left the folder": 1}})["P4"]["held"]


if __name__ == "__main__":                                   # no test tool is needed
    import pathlib, tempfile
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f(*([pathlib.Path(tempfile.mkdtemp())] if f.__code__.co_argcount else []))
            print("passed ", name)
