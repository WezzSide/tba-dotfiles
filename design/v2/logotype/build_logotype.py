#!/usr/bin/env python3
"""Draw the TBA // OS logotype as outlined paths (graphics brief §2, build 1.3 items A1 to A4).

Everything is constructed from a handful of numbers, so the lettering stays one system:
squared bowls, a small machined outer radius, sharp inner corners, 45-degree ink traps at
the joints, two slashes at the angle of the crack in the shield, and one stencil break.

  build_logotype.py            write the SVGs and PNGs next to this file
  build_logotype.py --check    exit 1 if the files on disk differ from what would be written

Needs Pillow for the PNGs. Units are font units on a 700-unit cap height.
"""
import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOKENS = json.loads((HERE.parents[2] / "tokens.json").read_text())["colors"]
INK = TOKENS["muted_white"]["value"]
ACCENT = TOKENS["virtu_red"]["value"]
CANVAS = TOKENS["void_black"]["value"]
DIM = TOKENS["non_text"]["value"]

H = 700.0           # cap height
# The crack in mark.svg runs (146,62) -> (139,80): 7 across for 18 down.
SLANT = 7 / 18


class Spec:
    """Proportions of one drawing of the lettering; small sizes snap these to whole pixels."""

    def __init__(self, h=H, stem=None, radius=None, trap=None, snap=False):
        s = h / H
        r = (lambda v: float(max(1, round(v)))) if snap else (lambda v: v)
        self.h = h
        self.snap = snap
        self.stem = stem if stem is not None else r(132 * s)
        self.bar = r(118 * s) if not snap else self.stem      # horizontals, a touch lighter than stems
        self.radius = radius if radius is not None else 0.12 * self.stem
        self.bowl = 0 if snap and h < 24 else (0.62 * self.stem if not snap else 1.0)
        self.trap = trap if trap is not None else (0.10 * self.stem if not snap else 0)
        self.track = r(150 * s)
        self.gap = r(290 * s)          # space on either side of the slashes
        self.slash = r(112 * s)        # horizontal thickness of one slash
        self.slash_gap = r(88 * s)     # white between the two slashes
        self.break_w = max(1.0, 0.032 * h) if not snap else 1.0
        self.w = {k: r(v * s) for k, v in dict(T=540, B=548, A=640, O=572, S=540).items()}
        self.r = r


# --- contours ---------------------------------------------------------------------------------
# A contour is a list of vertices (x, y, kind): kind is a radius for an outer corner,
# "trap" for an inner corner that gets an ink trap, or 0 for a sharp corner.

def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def segments(contour, trap):
    """Turn a vertex list into path segments: ("M", p), ("L", p), ("Q", ctrl, p)."""
    out = []
    n = len(contour)
    for i, (x, y, kind) in enumerate(contour):
        p = (x, y)
        a = contour[i - 1][:2]
        b = contour[(i + 1) % n][:2]
        u, v = _unit(a, p), _unit(p, b)
        if kind == "trap" and trap > 0:
            pts = [(x - u[0] * trap, y - u[1] * trap), (x - v[0] * trap, y - v[1] * trap),
                   (x + u[0] * trap, y + u[1] * trap), (x + v[0] * trap, y + v[1] * trap)]
            out += [("L", q) for q in pts]
        elif isinstance(kind, (int, float)) and kind > 0:
            cos = max(-1.0, min(1.0, -(u[0] * v[0] + u[1] * v[1])))
            half = math.acos(cos) / 2
            t = min(kind / math.tan(half) if half else 0, math.dist(a, p) / 2, math.dist(p, b) / 2)
            out.append(("L", (x - u[0] * t, y - u[1] * t)))
            out.append(("Q", p, (x + v[0] * t, y + v[1] * t)))
        else:
            out.append(("L", p))
    out[0] = ("M", out[0][-1]) if out[0][0] == "L" else out[0]
    if out[0][0] == "Q":                       # contour starts on a rounded corner
        out.insert(0, ("M", out[-1][-1]))
    return out


def rect(x0, y0, x1, y1, kinds=(0, 0, 0, 0)):
    return [(x0, y0, kinds[0]), (x1, y0, kinds[1]), (x1, y1, kinds[2]), (x0, y1, kinds[3])]


def glyph_T(s):
    w, h, st, r = s.w["T"], s.h, s.stem, s.radius
    l, rr = s.r((w - st) / 2), s.r((w - st) / 2) + st
    return [[(0, 0, r), (w, 0, r), (w, s.bar, r), (rr, s.bar, "trap"), (rr, h, r), (l, h, r),
             (l, s.bar, "trap"), (0, s.bar, r)]]


def glyph_B(s):
    w, h, st, r, bw = s.w["B"], s.h, s.stem, s.radius, s.bowl
    mid = s.r(h * 0.485)
    notch = 0.0 if s.snap else 0.34 * st
    waist = [(w, mid - notch, 0), (w - notch, mid, 0), (w, mid + notch, 0)] if notch else []
    outer = [(0, 0, r), (w, 0, bw)] + waist + [(w, h, bw), (0, h, r)]
    half = s.bar / 2
    top = rect(st, s.bar, w - st, s.r(mid - half), (0, 0, 0, "trap"))
    bottom = rect(st, s.r(mid - half) + s.bar, w - st, h - s.bar, ("trap", 0, 0, 0))
    return [outer, top, bottom]


def glyph_A(s):
    w, h, st, r = s.w["A"], s.h, s.stem, s.radius
    leg = st * 1.06                    # horizontal thickness of a slanted leg
    top = st * 1.02                    # flat apex
    tl = (w - top) / 2
    xl = lambda y: tl * (h - y) / h    # outer left edge
    xr = lambda y: w - xl(y)
    cb0 = s.r(h * 0.615)               # crossbar top and bottom
    cb1 = cb0 + s.bar
    apex_y = h - h * (w - 2 * leg) / (2 * tl)
    g = s.break_w
    # the stencil break runs at the angle of the slashes, a little left of centre
    cx = w / 2 - 0.02 * w
    gx = lambda y, side: cx + side * g / 2 - SLANT * (y - (cb0 + cb1) / 2)
    return [[(tl, 0, r), (w - tl, 0, r), (w, h, r), (w - leg, h, r),
             (xr(cb1) - leg, cb1, 0), (gx(cb1, 1), cb1, 0), (gx(cb0, 1), cb0, 0),
             (xr(cb0) - leg, cb0, 0), (w / 2, apex_y, 0), (xl(cb0) + leg, cb0, 0),
             (gx(cb0, -1), cb0, 0), (gx(cb1, -1), cb1, 0), (xl(cb1) + leg, cb1, 0),
             (leg, h, r), (0, h, r)]]


def glyph_O(s):
    w, h, st, bw = s.w["O"], s.h, s.stem, s.bowl
    return [rect(0, 0, w, h, (bw,) * 4), rect(st, s.bar, w - st, h - s.bar)]


def glyph_S(s):
    w, h, st, r, bw, b = s.w["S"], s.h, s.stem, s.radius, s.bowl, s.bar
    lip = s.r(0.11 * h)
    m0 = s.r((h - b) / 2)
    m1 = m0 + b
    return [[(0, 0, bw), (w, 0, r), (w, b + lip, r), (w - st, b + lip, r), (w - st, b, 0), (st, b, 0),
             (st, m0, 0), (w, m0, bw), (w, h, bw), (0, h, r), (0, h - b - lip, r), (st, h - b - lip, r),
             (st, h - b, 0), (w - st, h - b, 0), (w - st, m1, 0), (0, m1, bw)]]


def glyph_slash(s):
    lean = SLANT * s.h
    return [[(lean, 0, 0), (lean + s.slash, 0, 0), (s.slash, s.h, 0), (0, s.h, 0)]]


GLYPHS = {"T": glyph_T, "B": glyph_B, "A": glyph_A, "O": glyph_O, "S": glyph_S, "/": glyph_slash}
# Optical corrections in font units on the 700 cap height, added to the tracking after the left glyph.
KERN = {("T", "B"): -26, ("B", "A"): -34, ("O", "S"): -6, ("A", "/"): -70, ("/", "O"): -92, ("/", "/"): 0}


def layout(s, compact=False):
    """Return [(char, x, contours)] and the total width."""
    scale = s.h / H
    seq = list("TBA") + ["/", "/"] + list("OS")
    x, items = 0.0, []
    for i, ch in enumerate(seq):
        contours = GLYPHS[ch](s)
        items.append((ch, x, contours))
        width = max(p[0] for c in contours for p in c)
        if i == len(seq) - 1:
            x += width
            break
        nxt = seq[i + 1]
        if ch == "/" and nxt == "/":
            # the next slash starts one slash thickness plus the gap to the right
            x += s.slash + s.slash_gap
            continue
        beside_slash = "/" in (ch, nxt)
        # compact sets the slashes at plain tracking; the slash kerns only belong to the wide word gap
        kern = 0 if compact and beside_slash else KERN.get((ch, nxt), 0) * scale
        space = s.gap if beside_slash and not compact else s.track
        adv = width + space + kern
        x += s.r(adv) if s.snap else adv
    return items, x


# --- output -----------------------------------------------------------------------------------

def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def path_d(contours, dx, trap):
    parts = []
    for c in contours:
        for seg in segments(c, trap):
            if seg[0] == "Q":
                parts.append(f"Q{fmt(seg[1][0] + dx)} {fmt(seg[1][1])} {fmt(seg[2][0] + dx)} {fmt(seg[2][1])}")
            else:
                parts.append(f"{seg[0]}{fmt(seg[1][0] + dx)} {fmt(seg[1][1])}")
        parts.append("Z")
    return "".join(parts)


def flatten(contours, dx, trap, steps=6):
    polys = []
    for c in contours:
        pts = []
        for seg in segments(c, trap):
            if seg[0] == "Q":
                p0, c1, p1 = pts[-1], (seg[1][0] + dx, seg[1][1]), (seg[2][0] + dx, seg[2][1])
                for k in range(1, steps + 1):
                    t = k / steps
                    pts.append(((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * c1[0] + t * t * p1[0],
                                (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * c1[1] + t * t * p1[1]))
            else:
                pts.append((seg[1][0] + dx, seg[1][1]))
        polys.append(pts)
    return polys


def detail_layer(width, s):
    """Optional micro-detail for large sizes: baseline rule with ticks, a registration cross, a serial line."""
    y = s.h + 86
    ticks = "".join(f'<path d="M{fmt(x)} {fmt(y)}v{14 if i % 5 == 0 else 7}"/>'
                    for i, x in enumerate(i * width / 60 for i in range(61)))
    cross = f'<path d="M{fmt(width + 60)} {fmt(y - 22)}v44M{fmt(width + 38)} {fmt(y)}h44"/>'
    serial = (f'<text x="0" y="{fmt(y + 62)}" font-family="JetBrains Mono, DejaVu Sans Mono, monospace" '
              f'font-size="30" letter-spacing="6" fill="{DIM}" stroke="none">TBA//OS · BUILD 1.3 · VOID BLACK</text>')
    return (f'<g id="detail" fill="none" stroke="{DIM}" stroke-width="2">'
            f'<path d="M0 {fmt(y)}H{fmt(width)}"/>{ticks}{cross}{serial}</g>')


def svg_logotype(s, compact=False, ink=INK, accent=ACCENT, outline=False, detail=False, pad=0.0):
    items, width = layout(s, compact)
    body = []
    for ch, x, contours in items:
        colour = accent if ch == "/" else ink
        d = path_d(contours, x, s.trap)
        if outline:
            body.append(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{fmt(s.h / 70)}" stroke-linejoin="round"/>')
        else:
            body.append(f'<path d="{d}" fill="{colour}" fill-rule="evenodd"/>')
    extra_h = 190 if detail else 0
    extra_w = 110 if detail else 0
    if detail:
        body.append(detail_layer(width, s))
    vb = f"{fmt(-pad)} {fmt(-pad)} {fmt(width + extra_w + 2 * pad)} {fmt(s.h + extra_h + 2 * pad)}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img">'
            f'<title>TBA // OS</title>{"".join(body)}</svg>\n'), width


def svg_stacked(s):
    """Shield above the wordmark, locked proportions: shield height 2.2 cap heights, gap 0.55."""
    items, width = layout(s)
    mark = (HERE.parents[2] / "assets/collection/desktop/branding/void-black/mark.svg").read_text()
    inner = mark[mark.index(">", mark.index("<svg")) + 1:mark.rindex("</svg>")]
    inner = inner[inner.index("</title>") + len("</title>"):] if "</title>" in inner else inner
    size = 2.2 * s.h
    gap = 0.55 * s.h
    paths = "".join(f'<path d="{path_d(c, x, s.trap)}" fill="{ACCENT if ch == "/" else INK}" fill-rule="evenodd"/>'
                    for ch, x, c in items)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(width)} {fmt(size + gap + s.h)}" role="img">'
            f'<title>TBA // OS</title><g transform="translate({fmt((width - size) / 2)} 0) scale({fmt(size / 256)})">{inner}</g>'
            f'<g transform="translate(0 {fmt(size + gap)})">{paths}</g></svg>\n')


def png_logotype(s, path, compact=False, scale=1.0, ss=8, ink=INK, accent=ACCENT, bg=None, pad=0):
    """Rasterise the outlines directly; ss is the supersampling factor."""
    from PIL import Image, ImageChops, ImageDraw
    items, width = layout(s, compact)
    # one spare pixel so the edge correction never wraps around
    w, h = math.ceil(width * scale) + 2 * pad + 1, math.ceil(s.h * scale) + 2 * pad + 1
    def exact(mask):
        # Pillow fills a polygon including its far edge, one supersampled pixel too many to the right
        # and below. Keeping only pixels whose right and lower neighbours are also filled removes it.
        return ImageChops.darker(mask, ImageChops.darker(ImageChops.offset(mask, -1, 0), ImageChops.offset(mask, 0, -1)))

    layers = []
    for colour in (ink, accent):
        solid = Image.new("L", (w * ss, h * ss), 0)
        holes = Image.new("L", (w * ss, h * ss), 0)
        for ch, x, contours in items:
            if (ch == "/") != (colour == accent):
                continue
            for i, poly in enumerate(flatten(contours, x, s.trap)):
                pts = [((px * scale + pad) * ss, (py * scale + pad) * ss) for px, py in poly]
                # contours after the first are counters
                ImageDraw.Draw(holes if i else solid).polygon(pts, fill=255)
        mask = ImageChops.subtract(exact(solid), exact(holes))
        # BOX keeps whole-pixel stems exactly black or white; LANCZOS would ring into the next pixel
        layers.append((colour, mask.resize((w, h), Image.BOX if s.snap else Image.LANCZOS)))
    out = Image.new("RGBA", (w, h), bg or (0, 0, 0, 0))
    for colour, mask in layers:
        out.paste(Image.new("RGBA", (w, h), colour), (0, 0), mask)
    out.save(path, optimize=True)


def build(write):
    full = Spec()
    out = {}
    out["primary.svg"] = svg_logotype(full)[0]
    out["primary-detail.svg"] = svg_logotype(full, detail=True)[0]
    out["compact.svg"] = svg_logotype(full, compact=True)[0]
    out["stacked.svg"] = svg_stacked(full)
    out["mono-white.svg"] = svg_logotype(full, ink="#FFFFFF", accent="#FFFFFF")[0]
    out["mono-black.svg"] = svg_logotype(full, ink="#000000", accent="#000000")[0]
    out["outline.svg"] = svg_logotype(full, outline=True, pad=8)[0]
    changed = [n for n, text in out.items() if not (HERE / n).exists() or (HERE / n).read_text() != text]
    if not write:
        return changed
    for name, text in out.items():
        (HERE / name).write_text(text)
    png_logotype(full, HERE / "primary.png", scale=120 / H)
    png_logotype(full, HERE / "primary@2x.png", scale=240 / H)
    png_logotype(full, HERE / "compact.png", compact=True, scale=120 / H)
    png_logotype(full, HERE / "compact@2x.png", compact=True, scale=240 / H)
    # Hinted small sizes: the lettering is redrawn with every stem, bar and advance on whole pixels.
    for cap, stem in ((16, 3), (24, 4), (32, 6), (48, 9)):
        hinted = Spec(h=float(cap), stem=float(stem), snap=True)
        png_logotype(hinted, HERE / f"hinted-{cap}.png", ss=4)
        png_logotype(hinted, HERE / f"hinted-{cap}-compact.png", compact=True, ss=4)
    return changed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    changed = build(write=not a.check)
    if a.check and changed:
        print("differs from the generator:", ", ".join(changed))
        sys.exit(1)
    print("ok" if a.check else f"wrote {len(changed)} changed SVG(s) and the PNGs")


if __name__ == "__main__":
    main()
