"""The two drawings of this paper. The kit has no kind of figure for them; paper/build.py adds them to its lists for this build only.

`field`: groups of functions down, kinds of path across, one tile for each pair. Every kind has a small picture of its way over its column.
`answers`: one path, what each group answers, and where the file is: every answer is a line that ends in the folder it names."""
from kit.figures import theme as T
from kit.figures.canvas import Canvas, text_width, wrap
from kit.figures.parts import need
from kit.figures.signature import check_cases, foot

L, S, N = T.SIZE["label"], T.SIZE["small"], T.SIZE["name"]


# ---------------------------------------------------------------- the small pictures
def head(c, x, y, dx, dy, k, color="ink"):
    """An arrow head at (x, y) that points along (dx, dy)."""
    n = (dx * dx + dy * dy) ** .5
    ux, uy, a = dx / n, dy / n, 4.4 * k
    c.path(f"M{x:.1f} {y:.1f}L{x - a * ux - a * .62 * uy:.1f} {y - a * uy + a * .62 * ux:.1f}L{x - a * ux + a * .62 * uy:.1f} {y - a * uy - a * .62 * ux:.1f}Z", fill=color)


def file_mark(c, x, y, k, there=True):
    r = 3.1 * k
    if there:
        c.rect(x - r, y - r, 2 * r, 2 * r, "ink", rx=.8 * k)
    else:
        c.raw(f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" rx="{.8 * k:.1f}" stroke-width="{1.3 * k:.1f}" stroke-dasharray="{1.7 * k:.1f} {1.2 * k:.1f}" {c.paint(fill="surface", stroke="ink")}/>')


def way(c, kind, x, y, k=1.0):
    """The way of one kind of path, in a field of 42 by 34: the folder is the box, a dot is where the path begins, a bow is a link, a straight line is a step."""
    P = lambda a, b: (x + a * k, y + b * k)
    c.rect(*P(1, 2), 25 * k, 30 * k, "wash", rx=3 * k, stroke="line2", width=1.1)
    line = lambda *q: c.path("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in (P(*p) for p in q)), stroke="ink", width=1.5 * k)

    def bow(a, b, up=9, tip=True):
        (x1, y1), (x2, y2) = P(*a), P(*b)
        mx, my = (x1 + x2) / 2, min(y1, y2) - up * k
        c.path(f"M{x1:.1f} {y1:.1f}Q{mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}", stroke="ink", width=1.5 * k)
        if tip:
            head(c, x2, y2, x2 - mx, y2 - my, k)

    dot = lambda a, b, r=2.3: c.raw(f'<circle cx="{P(a, b)[0]:.1f}" cy="{P(a, b)[1]:.1f}" r="{r * k:.1f}" {c.paint(fill="ink")}/>')
    ring = lambda a, b: c.raw(f'<circle cx="{P(a, b)[0]:.1f}" cy="{P(a, b)[1]:.1f}" r="{2.6 * k:.1f}" stroke-width="{1.4 * k:.1f}" {c.paint(fill="surface", stroke="ink")}/>')
    if kind == "names":
        line((7, 9), (7, 26), (13, 26), (13, 13), (19, 13)); dot(7, 9); file_mark(c, *P(20, 13), k)
    elif kind == "link":
        bow((7, 20), (33, 19), 13); dot(7, 20); file_mark(c, *P(36, 22), k)
    elif kind == "link-up":
        bow((7, 24), (33, 24), 13); dot(7, 24); line((36, 24), (36, 12)); ring(36, 25); file_mark(c, *P(36, 9), k)
    elif kind == "via":
        bow((6, 25), (15, 24), 8, False); bow((15, 24), (33, 24), 13); dot(6, 25); ring(15, 25); line((36, 24), (36, 12)); ring(36, 25); file_mark(c, *P(36, 9), k)
    elif kind == "new":
        line((7, 9), (7, 22), (15, 22)); dot(7, 9); file_mark(c, *P(18, 22), k, False)
    elif kind == "new-link":
        bow((7, 24), (33, 24), 13); dot(7, 24); line((36, 24), (36, 12)); ring(36, 25); file_mark(c, *P(36, 9), k, False)
    elif kind == "nothing":
        bow((7, 20), (33, 19), 13); dot(7, 20); file_mark(c, *P(36, 22), k, False)
    else:
        need(False, f"no picture for {kind!r}")


def tile(c, state, x, y, w, h):
    """right: pale, a tick. escape: strong, an arrow that leaves its box. barred: an outline with a bar. some: the same, the bar a short one."""
    mx, my = x + w / 2, y + h / 2
    if state == "escape":
        c.rect(x, y, w, h, "alert", rx=4)
        c.path(f"M{mx + 1:.1f} {my - 7:.1f}H{mx - 9:.1f}V{my + 7:.1f}H{mx + 1:.1f}", stroke="sign", width=1.8)
        c.path(f"M{mx - 3.5:.1f} {my:.1f}H{mx + 8:.1f}", stroke="sign", width=2)
        c.path(f"M{mx + 11.5:.1f} {my:.1f}l-6 -4.4v8.8Z", fill="sign")
    elif state == "right":
        c.rect(x + .5, y + .5, w - 1, h - 1, "wash", rx=4)
        c.path(f"M{mx - 5:.1f} {my + .4:.1f}l3.4 3.4l6.6 -7.4", stroke="trace", width=1.7)
    else:
        c.rect(x + .8, y + .8, w - 1.6, h - 1.6, "surface", rx=4, stroke="ink", width=1.4)
        a = 8.5 if state == "barred" else 3
        c.rect(mx - a, my - 1.7, 2 * a, 3.4, "ink", rx=.8)


ORDER = ("escape", "right", "barred", "some")


def legend(c, d, y):
    x = 0
    for s in ORDER:
        t = d["states"][s]["label"]
        w = 25 + text_width(t, S, 500) + 16
        if x and x + w - 16 > c.w:
            x, y = 0, y + 22
        need(w - 16 <= c.w, f"the key is too wide: {t}")
        tile(c, s, x, y, 26, 16) if s != "escape" else _small_escape(c, x, y)
        c.text(x + 31, y + 11.8, t, "small", 500)
        x += w + 10
    return y + 16


def _small_escape(c, x, y):
    c.rect(x, y, 26, 16, "alert", rx=3)
    c.path(f"M{x + 13:.1f} {y + 3.6:.1f}H{x + 6.5:.1f}V{y + 12.4:.1f}H{x + 13:.1f}", stroke="sign", width=1.5)
    c.path(f"M{x + 10:.1f} {y + 8:.1f}H{x + 17.5:.1f}", stroke="sign", width=1.6)
    c.path(f"M{x + 20.5:.1f} {y + 8:.1f}l-4.6 -3.4v6.8Z", fill="sign")


def entries(names, room):
    """The names in lines that break between two names, never inside one."""
    out = []
    for n in names:
        need(long(n) <= room, f"too long for a line: {n}")
        if out and long(out[-1] + " · " + n) <= room:
            out[-1] += " · " + n
        else:
            out.append(n)
    return out


def star(c, x, y, r=5.2):
    """The mark of an advised function: a star around (x, y)."""
    from math import cos, pi, sin
    c.path("M" + "L".join(f"{x + q * sin(k * pi / 5):.1f} {y - q * cos(k * pi / 5):.1f}" for k in range(10) for q in [r if k % 2 == 0 else r * .45]) + "Z", fill="ink")


def starred(c, x, y, s):
    """A line of names; a name behind a star gets the mark and stands out."""
    for i, part in enumerate(s.split("★")):
        if i:
            star(c, x + 5.5, y - 4)
            x += STAR
            name = part.split(" ")[0]
            c.text(x, y, name, "small", 600)
            x += text_width(name, S, 600)
            part = part[len(name):]
        if part.strip():
            lead = len(part) - len(part.lstrip(" "))         # a space at the start of a text element is not drawn
            x += text_width(" " * lead, S)
            c.text(x, y, part.strip(" "), "small", color="body")
            x += text_width(part[lead:], S)


STAR = 12.5


def long(s):
    return text_width(s.replace("★", ""), S) + (STAR + 6) * s.count("★")


def field(c: Canvas, d: dict):
    check_cases(d)
    kinds, rows = d["kinds"], d["rows"]
    need(len(d["cases"]) == len(kinds) * len(rows), "one tile for each group and kind")
    slim = c.narrow
    right = 0 if slim else 82                                 # the counts at the end of a row
    x0 = 0 if slim else 300
    p = (c.w - x0 - right) / len(kinds)
    tw, th = min(p - 5, 46), 26

    def heads(y):
        """The groups of kinds, their pictures and their names. Returns the y under them."""
        for a, b, t in d["spans"]:
            xa, xb = x0 + a * p, x0 + b * p - 5
            c.text(xa, y + 9, t, "small", 600)
            c.line(xa, y + 14, xb, y + 14, "ink", 1.3)
        y += 21
        most = max(len(k["name"]) for k in kinds)
        for j, k in enumerate(kinds):
            way(c, k["id"], x0 + j * p + (tw - 42) / 2, y)
            for q, s in enumerate(k["name"]):
                c.text(x0 + j * p + tw / 2, y + 46 + 12.5 * q, s, "small", 500, "body", "middle")
        return y + 46 + 12.5 * (most - 1) + 9

    y = legend(c, d, 0) + (7 if slim else 14)
    ys = y if slim else y + 26                               # the key to the star: a line of its own, or the empty place beside the pictures
    star(c, 13, ys + 8, 6.4)
    for q, t in enumerate(wrap(d["star"], (c.w if slim else x0 - 24) - 31, S, 500)):
        c.text(31, ys + 12 + 13.4 * q, t, "small", 500)
    if slim:
        y += 32 + 13.4 * q
    y0 = y
    y = heads(y)
    if not slim:
        for q, s in enumerate(d["count_label"]):
            c.text(c.w, y0 + 34 + 12.5 * q + 12.5 * (3 - len(d["count_label"])), s, "small", 500, "body", "end")
    for i, r in enumerate(rows):
        if slim and i and i % 3 == 0:
            y = heads(y + 6)
        c.line(0, y, c.w, y, "line2" if i else "ink", 1 if i else 1.3)
        room = c.w if slim else x0 - 20
        t = y + 16
        for s in wrap(f'{r["name"]}', room, N if not slim else 12.5, 600):
            c.text(0, t, s, N if not slim else 12.5, 600)
            t += 15.5
        for s in entries(r["functions"], room):
            starred(c, 0, t, s)
            t += 13.4
        if slim:
            if r["escape"]:
                c.text(0, t + 1, f'{r["escape"]:,} of {d["outside"]:,} {d["count_words"]}', "small", 600, "alert")
                t += 14
            ty = t - 4
        else:
            ty = max(y + 8, (y + t) / 2 - th / 2 - 4)
        for j in range(len(kinds)):
            q = i * len(kinds) + j
            x = x0 + j * p
            c.case(q, x + tw / 2, ty + th / 2, cls="in")
            tile(c, d["cases"][q]["state"], x, ty, tw, th)
            c.end()
            c.marks.append((x, ty, x + tw, ty + th))
        if not slim:
            n = f'{r["escape"]:,}'
            c.text(c.w, ty + th / 2 + 5, n, 15, 600, "alert" if r["escape"] else "ink", "end")
        y = max(t - 5, ty + th + 6) if not slim else ty + th + 10
    c.line(0, y, c.w, y, "line2")
    c.h = foot(c, d, y + 10)


# ---------------------------------------------------------------- one path, many answers
def answers(c: Canvas, d: dict):
    need("stamp" in d and len(d.get("unit", "")) > 8, "the figure does not say what it shows")
    slim = c.narrow
    fw = 76 if slim else 150                                  # the two folders, as two standing bars
    xo, xb = c.w - fw, c.w - 2 * fw - (12 if slim else 30)
    y = 12
    c.text(0, y, d["asked"], "small", color="muted")
    c.text(0, y + 18, d["path"], N, 500, mono=True)
    c.text(0, y + 34, d["link"], "small", color="body", mono=True)
    top = y + 48
    for x, t, s in ((xb, d["in_name"], d["in_says"]), (xo, d["out_name"], d["out_says"])):
        c.text(x + fw / 2, top - 22, t, "label", 500, anchor="middle", mono=True)
        c.text(x + fw / 2, top - 8, s, "small", color="muted", anchor="middle")
    y = top
    hs = []
    x0 = 0
    for r in d["rows"]:
        lines = [(s, S, 400) for s in wrap(r["who"], xb - 14, S)]
        hs.append((y, 21 + 13.2 * len(lines) + 26, lines))
        y += hs[-1][1]
    c.rect(xb, top, fw, y - top, "wash", rx=5)
    c.rect(xo, top, fw, y - top, "wash", rx=5)
    for r, (ya, h, lines) in zip(d["rows"], hs):
        if ya > top:
            c.line(0, ya, c.w, ya, "line2")
        kernel, bad = r["ends"] == "file", r["ends"] == "in"
        t = ya + 17
        c.text(0, t, r["name"], "label", 600)
        for s, px, w in lines:
            t += 13.2
            c.text(0, t, s, "small", color="body")
        ym = ya + h - 11
        color = "alert" if bad else "ink"
        xe = {"in": xb + fw / 2, "out": xo + fw / 2, "file": xo + fw / 2, "stop": xb - 16}[r["ends"]]
        c.raw(f'<circle cx="3.4" cy="{ym:.1f}" r="3.2" {c.paint(fill=color)}/>')
        c.line(3.4, ym, xe - (7 if r["ends"] != "stop" else 0), ym, color, 3 if kernel or bad else 2)
        if r["ends"] == "stop":
            c.line(xe, ym - 7, xe, ym + 7, "ink", 3)
        elif kernel:
            c.rect(xe - 7, ym - 7, 14, 14, "ink", rx=2)
        else:
            c.path(f"M{xe + 1:.1f} {ym:.1f}l-9 -5.4v10.8Z", fill=color)
        # what was said, over the place it names
        if r["says"]:
            xt = xb if r["ends"] == "in" else xo
            for q, s in enumerate(r["says"]):
                c.text(xt + fw / 2, ym - 13 - 13 * (len(r["says"]) - 1 - q), s, "small", 500, color if bad else "ink", "middle", mono=True)
    c.h = foot(c, d, y + 8)


def field_social(c, d, x, y, w, h):
    """The field without its words: groups down, kinds across."""
    k = len(d["kinds"])
    x0, right = x + 440, 150
    p = (w - 440 - right) / k
    rh = min((h - 66) / len(d["rows"]), 62)
    for a, b, t in d["spans"]:
        c.text(x0 + a * p, y + 14, t, 19, 600)
        c.line(x0 + a * p, y + 24, x0 + b * p - 8, y + 24, "ink", 2)
    for q, s in enumerate(d["social"]["count"]):
        c.text(x + w, y - 8 + 22 * q, s, 18, 500, "body", "end")
    for i, r in enumerate(d["rows"]):
        ty = y + 40 + i * rh
        c.text(x, ty + rh / 2 + 4, r["short"], 25, 600)
        for j in range(k):
            s = d["cases"][i * k + j]["state"]
            tw, th = p - 8, rh - 8
            m = 1.25
            c.raw(f'<g transform="translate({x0 + j * p:.1f} {ty:.1f}) scale({m})">')
            tile(c, s, 0, 0, tw / m, th / m)
            c.raw("</g>")
        c.text(x + w, ty + rh / 2 + 5, f'{r["escape"]:,}', 27, 600, "alert" if r["escape"] else "ink", "end")


def table_of_answers(d):
    return ["Who", "Function", "What it said", "Where that is"], [[r["name"], r["who"], " ".join(r["says"]) or "an error", {"in": "inside", "out": "outside", "file": "outside: the file", "stop": "nowhere"}[r["ends"]]] for r in d["rows"]]


def register():
    from kit import render, social
    from kit.figures import signature, templates

    templates.KINDS.update(field=field, answers=answers)
    signature.EXPLORE.add("field")
    social.KINDS["field"] = field_social
    old = render.table_of
    render.table_of = lambda kind, d: table_of_answers(d) if kind == "answers" else old(kind, d)
