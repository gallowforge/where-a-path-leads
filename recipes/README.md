# Where may a new file go? One recipe, eight languages

Added after the results were known; steps 2 and 4 were made stricter after a review. Each file has one function `place(path)`: it gives the real path of a file
that exists, and of a file that is about to be made. Compare the answer with the resolved folder, name by name, and open the answer, not the path.

1. Ask the function for files that exist. If it answers, that is the place.
2. If it reports that the file is missing, split at the last slash. Refuse `.`, `..` and an empty name.
3. Ask the same function for the folder that remains.
4. Look at the name in that folder without following a link (`lstat`, not `exists`). If anything is there, or you cannot look, refuse.
5. Otherwise the folder and the name together are the place.

Step 4 is where a copy goes wrong: a test that follows links says that nothing is there when a link to nothing stands there.

Between the answer and the opening the disk can change. Only a call that checks while it opens (`os.Root` in Go, `openat2`) closes that gap.

`run.sh` puts every recipe through the paths of the study, `hard.py` puts the recipes and the functions of Table 1 through cases made by hand.
