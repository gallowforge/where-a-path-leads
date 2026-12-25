"""The functions under test, and the rule by which they were chosen.

Rule: in each language, every function of its standard library (for the shell: GNU coreutils) whose documentation says that it takes a path and
gives back a path from which ".." has been removed or in which links have been followed. Not chosen: functions that only make a path absolute
(std::path::absolute, File::Spec->rel2abs), that leave ".." standing (File::Spec->canonpath), that read one link (readlink), that are not in a
stable release (Path::normalize_lexically of Rust), and second names of a chosen function: filepath.Abs = Clean, path.Clean, path.normalize,
os.path.abspath, File.absolute_path, Pathname#realpath, Cwd::abs_path, fs.realpath and fs.promises.realpath, readlink -f = realpath, realpath -s.
`text`: the documentation says that it works on the text and does not look at the disk."""
B = "/out/bin/"
T = "/study/tools/inst/"
D = "/study/harness/drivers/"
CMD = {"go": [B + "go"], "c": [B + "c"], "cpp": [B + "cpp"], "rust": [B + "rust"], "java": [T + "jdk/bin/java", "-cp", B + "java", "Paths"], "node": [T + "node/bin/node", D + "node.js"],
       "node24": [T + "node24/bin/node", D + "node.js"], "python": ["/usr/bin/python3", "-I", "-B", D + "python.py"], "ruby": ["/usr/bin/ruby", D + "ruby.rb"], "perl": ["/usr/bin/perl", D + "perl.pl"], "php": [T + "php/sapi/cli/php", "-n", D + "php.php"],
       "cs": [T + "dotnet/dotnet", B + "cs/paths.dll"], "shell": ["/usr/bin/bash", D + "shell.sh"]}
FUNCTIONS = [  # id, language as printed, driver, name, works on the text only
    ("c-realpath", "C", "c", "realpath", False),
    ("cpp-lexically_normal", "C++", "cpp", "lexically_normal", True),
    ("cpp-canonical", "C++", "cpp", "canonical", False),
    ("cpp-weakly_canonical", "C++", "cpp", "weakly_canonical", False),
    ("cs-getfullpath", "C#", "cs", "Path.GetFullPath", True),
    ("cs-resolvelinktarget", "C#", "cs", "File.ResolveLinkTarget", False),
    ("go-clean", "Go", "go", "filepath.Clean", True),
    ("go-evalsymlinks", "Go", "go", "filepath.EvalSymlinks", False),
    ("java-normalize", "Java", "java", "Path.normalize", True),
    ("java-torealpath", "Java", "java", "Path.toRealPath", False),
    ("java-getcanonicalpath", "Java", "java", "File.getCanonicalPath", False),
    ("node-resolve", "Node.js", "node", "path.resolve", True),
    ("node-realpath", "Node.js", "node", "fs.realpathSync", False),
    ("node-realpath-native", "Node.js", "node", "fs.realpathSync.native", False),
    ("perl-realpath", "Perl", "perl", "Cwd::realpath", False),
    ("perl-fast_abs_path", "Perl", "perl", "Cwd::fast_abs_path", False),
    ("php-realpath", "PHP", "php", "realpath", False),
    ("python-normpath", "Python", "python", "os.path.normpath", True),
    ("python-realpath", "Python", "python", "os.path.realpath", False),
    ("python-realpath-strict", "Python", "python", "os.path.realpath(strict=True)", False),
    ("python-realpath-missing", "Python", "python", "os.path.realpath(strict=ALLOW_MISSING)", False),
    ("python-resolve", "Python", "python", "Path.resolve", False),
    ("python-resolve-strict", "Python", "python", "Path.resolve(strict=True)", False),
    ("ruby-expand_path", "Ruby", "ruby", "File.expand_path", True),
    ("ruby-cleanpath", "Ruby", "ruby", "Pathname#cleanpath", True),
    ("ruby-realpath", "Ruby", "ruby", "File.realpath", False),
    ("ruby-realdirpath", "Ruby", "ruby", "File.realdirpath", False),
    ("rust-canonicalize", "Rust", "rust", "fs::canonicalize", False),
    ("shell-realpath", "Shell", "shell", "realpath", False),
    ("shell-realpath-e", "Shell", "shell", "realpath -e", False),
    ("shell-realpath-m", "Shell", "shell", "realpath -m", False),
    ("shell-realpath-ms", "Shell", "shell", "realpath -m -s", True),
]
# Not in the count, because the rule takes one release of each language: the older of the two release lines of Node.js that its makers still support.
BESIDE = [("node24-realpath", "Node.js 24", "node24", "fs.realpathSync", False), ("node24-realpath-native", "Node.js 24", "node24", "fs.realpathSync.native", False)]   # the second was added after the results
# what the documentation promises, as quoted in docs.toml: "text" (the disk is not looked at), "exists" (every link is followed, and the file must exist),
# "missing" (every link is followed, and names that do not exist are allowed), "last" (only the last name is followed)
PROMISE = {"cpp-weakly_canonical": "missing", "cs-resolvelinktarget": "last", "java-getcanonicalpath": "missing", "perl-realpath": "missing", "perl-fast_abs_path": "missing",
           "python-realpath": "missing", "python-realpath-missing": "missing", "python-resolve": "missing", "ruby-realdirpath": "missing", "shell-realpath": "missing", "shell-realpath-m": "missing"}
PROMISE |= {f[0]: "text" if f[4] else "exists" for f in FUNCTIONS + BESIDE if f[0] not in PROMISE}
