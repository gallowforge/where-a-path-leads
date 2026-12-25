#!/usr/bin/env python3
"""build.py COMMAND [--strict]: the commands of the paper kit, for this paper, with its two drawings added to the kinds of figure the kit knows.
The kit is used as it is. Run through paper/build.sh, which finds the kit and its Python."""
import os, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE / "where-a-path-leads"
sys.path[:0] = [os.environ["PAPER_KIT"], str(PAPER)]
import drawings
from kit import ROOT, cli

for f in (HERE.parent / "results").glob("*.json"):           # the results of the harness are the data of the paper
    shutil.copy(f, PAPER / "data" / f.name)
shutil.copy(HERE.parent / "harness/functions.py", PAPER / "data/functions.py")
drawings.register()
cmd, *flags = sys.argv[1:] or ["all", "--strict"]
sys.argv = ["paper", cmd, str(PAPER), *flags]
cli.main()
if cmd in ("all", "build"):
    out = HERE.parent / "public"
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "out" / PAPER.name, out, dirs_exist_ok=True)
    print(out)
