::: abstract
Programs often ask: is this file inside that folder? CWE, the public list of software weaknesses, advises a built-in function that removes `..` (one folder up) and symbolic links (names that stand for another path), and names five. We gave these and {{cwe.others}} others the same {{n.leads}} paths on Linux and let the kernel open or create each file. [`realpath` of C, Perl and PHP never called an outside file inside]{.claim holds="cwe.held.v == 3 and g.exists.escape.v == 0 and g.slash.escape.v == 0"}. [`getCanonicalPath` of Java did for {{g.nothing.escape:kn}} outside paths, all of them links to a missing target]{.claim holds="nothing.elsewhere.v == 0 and g.nothing.escape.v > 0"}, and `GetFullPath` of .NET for {{g.text.escape}}. [In {{lang.new.none:kn}} languages no tested function is right for every new file]{.claim holds="lang.new.none.v == 8"}.

**What to call.** If the file exists: a function in row three of @fig:field (Node.js: the native one; C#: that of C). If it may be new: `Cwd::realpath` in Perl, `os.path.realpath` with `strict=os.path.ALLOW_MISSING` in Python, `File.realdirpath` in Ruby, elsewhere the recipe under @tab:call. Compare answer and folder name by name, and open the answer, not the path. The check reads the disk and refuses some harmless names. [We counted made-up paths on one system, not real programs.]{.limit}
:::

# What to do {#answer}

![](figures/field.toml)

| Language | The file exists | It may be new | Checks while it opens |
|:---------|:------------------|:--------------|:----------------------|
| C | `realpath` | recipe | `openat2` |
| C++ | `canonical` | recipe | `openat2`, called as in C |
| C# | none: call C's `realpath` | recipe, with C's `realpath` | |
| Go | `filepath.EvalSymlinks` | recipe | `os.Root` |
| Java | `Path.toRealPath` | recipe | |
| Node.js | `fs.realpathSync.native` | recipe | |
| Perl | `Cwd::realpath` | `Cwd::realpath` | |
| PHP | `realpath` | recipe | |
| Python | `os.path.realpath`, `strict=True` | the same, `strict=os.path.ALLOW_MISSING` | |
| Ruby | `File.realpath` | `File.realdirpath` | |
| Rust | `fs::canonicalize` | recipe | |
| Shell | `realpath -e` | none | |

: What to call, on Linux {#tab:call .page note="Each function and each recipe went through all paths and {{hard.n}} harder cases made by hand: no outside path was called inside, and no file that exists was refused. Calls that check while they open were tested from C and Go only."}

Give the function the folder, and then the folder and the path joined by a slash. Do not join them with a function that removes `..`, such as `path.join` of Node.js or `filepath.Join` of Go. Compare the two answers name by name, and open the answer, not the path.

**The recipe** for a file that may be new:

1. Ask the function for files that exist. If it answers, that is the place.
2. If it reports that the file is missing, split at the last slash. Refuse `.`, `..` and an empty name.
3. Ask the same function for the folder that remains.
4. Look at the name in that folder without following a link (`lstat`, not `exists`). If anything is there, or you cannot look, refuse.
5. Otherwise the folder and the name together are the place.

Our code for it, in {{rec.n}} languages, lies beside the paper. [It never called an outside path inside and refused no file that exists]{.claim holds="rec.bad.v == 0"}. It refuses {{rec.barred:kn}} harmless new paths: {{rec.dead}} links to nothing, and names that end in a slash.

**What stays open.** The disk can change between the check and the opening. Only a call that checks while it opens closes that gap.

# What was known {#known}

Liu et al. came first [@liu2026wormholes]. They compared path functions of ten languages by strategy, found that they disagree, and turned the differences into attacks. We add a test of the standard advice, counts for each function against the kernel, the case of a new file, and a recipe. They place `weakly_canonical` among the functions that shorten the text before they read the disk. We saw something else in libstdc++ of [GCC 16.2.1]{.typed reason="version, printed by the program"}: [it was right for all {{weakly.up:n}} paths with a link and then `..`]{.claim holds="weakly.up.v == 8171"}, and its source, the same in [13.3.0]{.typed reason="the version in Table 9 of the cited paper; both sources compared"}, the version that they name, asks the disk name by name.

That links make `..` ambiguous is Rob Pike's point, from [2000]{.typed reason="year of the cited paper"} [@pike2000dotdot]. Our method is close to SibylFS, which tests file systems against a model [@ridge2015sibylfs]. Flanders gives an algorithm on text and assumes that there are no links [@flanders2019traversal]. The fault of `getCanonicalPath` was reported in public before [@zip4j594]. CWE describes the two weaknesses in entries of their own [@cwe22; @cwe59].

# How we measured {#method}

**Paths.** A grammar has {{n.words}} words: a file, a folder, a missing name, `..`, `.`, an empty name, and ten kinds of link. A link may point inside, outside, upward, at another link, through a link and `..`, at itself or at nothing. All sequences of one to four words make {{n.paths}} paths, on a tree in which each folder holds the same names. Of the paths, {{n.leads}} go somewhere: {{n.there}} to something that exists and {{n.new}} to a place where something can be created. {{n.in}} of them stay inside the folder and {{n.out}} go outside.

**Truth.** The kernel opens the path, or creates the file. We read the place from the open file and check it by a search for the same file in the tree. No path function takes part.

**Functions.** We took each function of a standard library that by its documentation takes a path and gives one back with `..` removed or links followed; for the shell, GNU coreutils. The {{n.functions}} functions ran on [Linux 7.3.10 with glibc 2.44, libstdc++ of GCC 16.2.1, .NET 10.0.16, Go 1.27.5, OpenJDK 25.0.5.1, Node.js 26.15.1, Perl 5.44.0, PHP 8.6.1, Python 3.14.10, Ruby 3.4.13, Rust 1.101.0 and coreutils 9.12]{.typed reason="versions, printed by the programs themselves (harness/versions.sh)"}, in a sandbox without a network. A second full run gave the same answers.

**Groups.** The columns of @fig:field come from the words of a path alone. The rows are functions that gave the same answers, so they *are* made from the answers. A final slash does not count as a difference; if it did, there would be {{groups.exact}} groups.

# Results {#results .results}

## The advice {#advice}

| Group | Advised | Functions | Kernel's place | Other name | Another place | Refused | Outside, but called inside | Inside, but refused |
|:------|:----|--:|--:|--:|--:|--:|--:|--:|
| Every link, new files too | | {{g.all.n}} | {{g.all.same}} | {{g.all.alias}} | {{g.all.other}} | {{g.all.refused}} | {{g.all.escape}} | {{g.all.barred}} |
| The same, but refuses `new/` | Perl | {{g.slash.n}} | {{g.slash.same}} | {{g.slash.alias}} | {{g.slash.other}} | {{g.slash.refused}} | {{g.slash.escape}} | {{g.slash.barred}} |
| Every link, if the file exists | C, PHP | {{g.exists.n}} | {{g.exists.same}} | {{g.exists.alias}} | {{g.exists.other}} | {{g.exists.refused}} | {{g.exists.escape}} | {{g.exists.barred}} |
| Stops at a link to nothing | Java | {{g.nothing.n}} | {{g.nothing.same}} | {{g.nothing.alias}} | {{g.nothing.other}} | {{g.nothing.refused}} | {{g.nothing.escape}} | {{g.nothing.barred}} |
| The last name only | | {{g.last.n}} | {{g.last.same}} | {{g.last.alias}} | {{g.last.other}} | {{g.last.refused}} | {{g.last.escape}} | {{g.last.barred}} |
| The text only | ASP.NET | {{g.text.n}} | {{g.text.same}} | {{g.text.alias}} | {{g.text.other}} | {{g.text.refused}} | {{g.text.escape}} | {{g.text.barred}} |

: Answers of the six groups, each function alone {#tab:groups .page note="Advised: named by CWE. The answer: of {{n.leads}} paths. The check: of {{n.out}} paths that go outside and {{n.in}} that stay inside."}

The entry on path traversal says: "Use a built-in path canonicalization function (such as realpath() in C) that produces the canonical version of the pathname, which effectively removes '..' sequences and symbolic links" [@cwe22]. It names `realpath` in C, `getCanonicalPath` in Java, `GetFullPath` in ASP.NET, `realpath` or `abs_path` in Perl, and `realpath` in PHP. The entry speaks for all systems; we tested one, and ASP.NET's function as that of .NET on Linux.

**[Three of the five held]{.claim holds="cwe.held.v == 3 and cwe.n.v == 5"}.** With C's, Perl's and PHP's function no outside path was called inside (@tab:groups). C's and PHP's refuse every file that does not exist yet. In Perl the two names are one function.

**`getCanonicalPath` misses links to nothing**, and only those: {{g.nothing.escape}} of {{nothing.n}} (@fig:answers). Its page says that it typically resolves links, and that the exact form depends on the system [@javafile]. `weakly_canonical` does the same, as the standard of C++ says: a link counts as existing only if its target does [@cppdraft]. A program that opens the approved answer creates a file outside in all {{g.nothing.opened}} cases. For {{approved.java}} more paths in Java and {{approved.cpp}} in C++ the kernel refuses the path, but the approved answer opens outside.

![](figures/answers.toml)

**`GetFullPath` removes `..` but never looks at a link.** Its answers were the same when the tree was not there at all, and it calls {{g.text.escape:kn}} outside paths inside. So do all {{g.text.n}} functions that read only the text. [The pages of {{text.said}} say so; those of `GetFullPath`, `path.resolve` and `File.expand_path` say nothing about links]{.claim holds="text.silent.v == 3"}.

## A file about to be created {#new}

The paths include {{n.new.files}} at which a new file can be made. [Python, Perl and Ruby have a function that names the right place for all of them; the other {{lang.new.none}} languages have none]{.claim holds="lang.new.none.v == 8"}. The nearest are `getCanonicalPath` and `weakly_canonical`, right for {{java.new.right}} and wrong at each link to nothing. We found no function of .NET that follows every link: `ResolveLinkTarget` asks about one link, and where it finds none we took `GetFullPath`.

## Other ways to go wrong {#other}

**An older Node.js.** In Node.js [24.24.0]{.typed reason="version, printed by the program"} `fs.realpathSync` names another place for {{node24.other:kn}} paths to things that exist, and {{node24.escape}} outside paths are called inside. [`fs.realpathSync.native` is right there too]{.claim holds="node24.native.v == 0"}. The repair came with [26.14.0]{.typed reason="version in the cited list of changes"} [@node26changes].

**Letters instead of names.** Our folder `base` has a neighbour `base-old`. If a program only tests whether the answer begins with the letters of the folder, up to {{prefix:kn}} outside paths pass, even with a function that is always right.

**Calls that check while they open.** `os.Root` of Go and `openat2` with `RESOLVE_BENEATH` promise to stay in the folder [@goroot; @openat2]. [Both did, for all paths]{.claim holds="door.root.left.v == 0 and door.beneath.left.v == 0"}. They refuse {{door.root.refused:kn}} harmless paths, exactly those that step outside on the way or use an absolute link. The gap that they close, between check and use, was described long ago [@bishop1996toctou].

## What became of each prediction {#predictions}

A program judged the four predictions in the wording of the plan. All {{p.held}} held, one of them with a condition.

1. *Functions documented to follow all links are right for all files that exist.* Held, for {{p1.n}} functions.
2. *Functions that demand an existing file never call an outside path inside, and refuse every harmless new one.* Held for the {{p2.n}} functions of our list. But by its page, which we read too late, `Cwd::realpath` belongs on that list, and it lets {{p2.perl}} harmless new paths pass. With it, the second part would be refuted.
3. *Java is not alone: `weakly_canonical` has this fault too, and only at links to nothing.* Held. Java's we had seen in a trial.
4. *`os.Root` and `openat2` never leave the folder and refuse some harmless paths.* Held.

# The strongest objection {#objection}

*Nothing here is a fault of a library: the documentation says it.* For most functions this is true. Python's page even warns that `normpath` may change the meaning of a path with links [@pythonospath]. The fault arises when a program uses such an answer for a check, and there we count how often it is wrong. In a folder where nobody can place a link, the text functions are enough: they were right for all paths without a link.

# What these numbers do not say {#limits .limits}

- The counts depend on the grammar, which has many links. They do not say how often a real program meets such a path.
- We tested one Linux system with one C library. Windows, macOS and other C libraries may differ.
- Names longer than the system allows are not in the grammar. @tab:call was chosen so that they are refused.
- Mounted folders, a disk that changes during the check, and relative folders were not tested.

# Changes from the plan {#deviations .deviations}

The focus on the advice and on new files was chosen after the results, when a reader of the draft found the study of Liu et al., which our search had missed. The recipe, the hard cases, the rule for "every new file", the reasons why the opening calls refuse, and `fs.realpathSync.native` of Node.js [24]{.typed reason="the older release line that is still supported"} were also added after the results. We stopped the run twice to let its parts run side by side; finished parts were kept. After the first judging we repaired an error in our program, which mixed up answers with and without a final slash. No prediction and no count of the check changed.

# What follows {#conclusion .conclusion}

The advice holds for three of the five functions that it names. [On our paths, only functions that follow every link, a link to nothing included, never called an outside file inside]{.claim holds="g.all.escape.v == 0 and g.slash.escape.v == 0 and g.exists.escape.v == 0 and g.nothing.escape.v > 0"}. For a new file, {{lang.new.none:kn}} languages need the recipe. [This holds for the paths of our grammar on one Linux system, and for a disk that does not change in between.]{.limit}

# Statements {#statements .unnumbered}

**Data and code:** the grammar, the programs, all raw answers, the quoted documentation and the recipes are at https://github.com/gallowforge/where-a-path-leads. One command computes every number and figure again. **Interests:** the author has fixed a fault of this kind in an open tool written in Go. **Time stamps:** a hash of the plan was sent to public time-stamp servers [six seconds]{.typed reason="17:47:03 and 17:47:09 UTC, from the log"} before the run began. That is too close for the public record to show the order, so the order rests on our own log. **Use of AI:** The author set the goals and the quality standard, directed and supervised the work through an agent harness, followed the runs and results throughout, and decided what was kept, changed or dropped. Language-model agents wrote code, ran the experiments, made labels and reviewed drafts, as stated in each section. Here Claude Opus 5.6 wrote the plan, the programs and this text and ran the experiment. Claude Sonnet 5.6 read the draft as a critic: it counted the main numbers of that draft again with a program of its own, tried to break @tab:call and the recipe, opened the cited works, and found the study of Liu et al. This study has no labels. No person has checked the programs, the numbers or the citations by hand.
