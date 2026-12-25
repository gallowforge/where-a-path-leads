"""Opens every page of docs.toml and looks for its quote, word for word. Goes online; run by hand:  quotes.py"""
import concurrent.futures as cf, html, json, pathlib, re, sys, tomllib, urllib.request
root = pathlib.Path(__file__).resolve().parent.parent
D = tomllib.loads((root / "docs.toml").read_text())
flat = lambda s: re.sub(r"[\s\u200b]+", "", s.translate({0x2019: "'", 0x2018: "'", 0x201c: '"', 0x201d: '"'}))
def page(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
        return flat(html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"(?s)<!--.*?-->", "", r.read().decode("utf-8", "replace")))))
urls = sorted({d["url"] for d in D.values()})
with cf.ThreadPoolExecutor(6) as ex:
    text = dict(zip(urls, ex.map(page, urls)))
found = {k: flat(d["quote"]) in text[d["url"]] for k, d in D.items()}
print(*(k for k, v in found.items() if not v), f"{sum(found.values())} of {len(found)} quotes found", sep="\n")
(root / "results/quotes.json").write_text(json.dumps({k: {"links": D[k]["links"], "found": v} | {x: D[k][x] for x in ("names",) if x in D[k]} for k, v in found.items()}, indent=1) + "\n")
sys.exit(not all(found.values()))
