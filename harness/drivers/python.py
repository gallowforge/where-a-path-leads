import errno, os, pathlib, sys
f = {"os.path.normpath": os.path.normpath,
     "os.path.realpath": os.path.realpath,
     "os.path.realpath(strict=True)": lambda p: os.path.realpath(p, strict=True),
     "os.path.realpath(strict=ALLOW_MISSING)": lambda p: os.path.realpath(p, strict=os.path.ALLOW_MISSING),
     "Path.resolve": lambda p: str(pathlib.Path(p).resolve()),
     "Path.resolve(strict=True)": lambda p: str(pathlib.Path(p).resolve(strict=True))}[sys.argv[1]]
start = int(sys.argv[3])
for i, p in enumerate(open(sys.argv[2]).read().split("\n")[:-1]):
    if i < start:
        continue
    try:
        s = f"{i}\tO\t{f(p)}\n"
    except (OSError, RuntimeError) as e:
        s = f"{i}\tE\t{type(e).__name__}: {errno.errorcode.get(getattr(e, 'errno', None), e)}\n"
    os.write(1, s.encode())
