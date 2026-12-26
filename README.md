# Is this file in that folder? The advice, tested

A program that must keep to one folder asks its standard library where a path leads, and checks whether the answer lies inside. CWE, the public list of software weaknesses, [advises five functions](https://cwe.mitre.org/data/definitions/22.html) for this. We gave the same 69,904 paths to these five and to 27 others, from 11 languages and the shell, and compared each answer with the place where the Linux kernel opens or creates the file.

**Read the paper:** [5 pages](public/where-a-path-leads.pdf). Preprint, not peer reviewed.

![Of the five functions that CWE advises, three never call an outside file inside, and two do](public/social.png)

## The answer

1. `realpath` of C, Perl and PHP never called an outside file inside. `getCanonicalPath` of Java did for 504 of 15,676 outside paths, all of them links to nothing. `GetFullPath` of .NET did for 13,461: it works on the text and follows no link.
2. For a file that does not exist yet, no function that we tested is right for every path in 8 of 11 languages.
3. A recipe of five steps closes that gap. It is written out in [eight languages](recipes/): C, C++, C#, Go, Java, JavaScript, PHP and Rust.

What to call in your language: Table 1 of the paper.

**The limits.** The counts belong to our grammar of paths, which has many links; they are not rates in real programs. We tested one Linux system, and a disk that does not change between the check and the opening. Windows and macOS may differ.

## Run it

```
./make.sh        # every number, figure and page again, from the raw answers
./make.sh run    # the same after a new run of every function; fetches the languages, checked by checksum
```

Needs Linux on x86-64 with `bubblewrap`, `systemd`, `zstd`, `poppler`, `python3` and [`uv`](https://docs.astral.sh/uv/). The first build fetches the pinned tools of the paper kit. C, C++, Perl, Python, Ruby and the shell are those of the system; the versions of our run are in `raw/run.tar.zst`, file `versions`. With other versions the answers may differ; `make.sh run` says where. Every function runs in a sandbox without network that can write only to its own folder.

## Where things are

| | |
|---|---|
| `PLAN.md`, `PLAN.md.ots` | the plan, fixed before the counted run, and its time stamp |
| `harness/world.py` | the grammar of the paths and the tree of links |
| `harness/kernel.py` | the truth: opens or creates each path and finds the file again |
| `harness/functions.py` | the functions, and the rule by which they were chosen |
| `harness/drivers/` | one small program for each language |
| `harness/judge.py`, `harness/after.py` | the counts and the predictions; what was added after the results |
| `recipes/` | the recipe in eight languages, and `hard.py`, 26 harder cases for it and for Table 1 |
| `docs.toml`, `harness/quotes.py` | what the documentation says, word for word, and the program that finds each quote again (online) |
| `raw/`, `results/` | all raw answers; the counts made from them |
| `tests/` | tests with planted answers, one of them without any fault |
| `pilot/` | twenty paths tried before the plan; not counted |
| `paper/`, `paper-kit/` | text, figures and their data; the program that sets the paper and checks it |
| `SHA256SUMS` | the hash of every file here: `sha256sum -c SHA256SUMS` |

The stamp shows that the plan existed when the public servers took its hash, a few seconds before the run began. That is too close for the public record to show the order; that the plan came first rests on our own log. What changed from the plan is in the paper.

## Who

By Ali Husain, [gallowforge.dev](https://gallowforge.dev/). The author set the goals and directed the study; language models wrote the programs and the text. The paper says which model did what.

Code: MIT (`LICENSE-CODE.txt`). Text, data and figures: CC BY 4.0 (`LICENSE-TEXT.txt`). To cite: `CITATION.cff`.
