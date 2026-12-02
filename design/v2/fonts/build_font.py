#!/usr/bin/env python3
"""Build TBA Caps, the font of the TBA // OS lettering (graphics brief §2, build 1.3 item A6).

The glyphs are the constructions in ../logotype/build_logotype.py, so the font and the logotype
cannot drift apart. Caps only: lowercase letters map to the capitals.

  build_font.py            write TBA-Caps.ttf and, if grub-mkfont exists, TBA-Caps-16.pf2 and -24.pf2

Needs fontTools. Units: 1000 per em, cap height 700.
"""
import shutil
import subprocess
import sys
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "logotype"))
import build_logotype as lt  # noqa: E402

FAMILY = "TBA Caps"
ASCENT, DESCENT = 800, -200
NAMES = {"/": "slash", ".": "period", ":": "colon", "-": "hyphen", "_": "underscore", "(": "parenleft",
         ")": "parenright", "↑": "arrowup", "↓": "arrowdown", "›": "guilsinglright",
         "·": "periodcentered", "[": "bracketleft", "]": "bracketright", ",": "comma", "'": "quotesingle", "+": "plus",
         **{str(d): n for d, n in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"])}}


def area(points):
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1])) / 2


def draw(contours, spec, lsb):
    """Outline one glyph: font y runs upward, outer contours clockwise and counters the other way."""
    pen = TTGlyphPen(None)
    for i, contour in enumerate(contours):
        segs = [(seg[0], [(x + lsb, lt.H - y) for x, y in seg[1:]]) for seg in lt.segments(contour, spec.trap)]
        on_curve = [pts[-1] for _, pts in segs]
        clockwise = area(on_curve) < 0
        if clockwise == lt.is_counter(contours, i):          # wrong way round for its role
            start = segs[0][1][-1]
            flipped, ends = [], [start] + [pts[-1] for _, pts in segs[1:]]
            for k in range(len(segs) - 1, 0, -1):
                kind, pts = segs[k]
                flipped.append((kind, pts[:-1] + [ends[k - 1]]))
            segs = [("M", [ends[-1]])] + flipped
        pen.moveTo(segs[0][1][-1])
        for kind, pts in segs[1:]:
            pen.lineTo(pts[0]) if kind == "L" else pen.qCurveTo(*pts)
        pen.closePath()
    return pen.glyph()


def build():
    spec = lt.Spec(stencil=False)
    side = round(spec.track / 2)            # the tracking is split over both sides of every glyph
    glyphs, metrics, cmap = {".notdef": TTGlyphPen(None).glyph(), "space": TTGlyphPen(None).glyph()}, {}, {32: "space"}
    metrics[".notdef"] = (500, 0)
    metrics["space"] = (round(spec.word - spec.track), 0)
    for ch, fn in lt.GLYPHS.items():
        name = NAMES.get(ch, ch)
        contours = fn(spec)
        glyphs[name] = draw(contours, spec, side)
        width = max(p[0] for c in contours for p in c)
        metrics[name] = (round(width + 2 * side), side)
        cmap[ord(ch)] = name
        if ch.isalpha():
            cmap[ord(ch.lower())] = name
    order = list(glyphs)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT)
    version = (HERE.parents[2] / "VERSION").read_text().strip()
    fb.setupNameTable({"familyName": FAMILY, "styleName": "Bold", "uniqueFontIdentifier": f"{FAMILY} Bold {version}",
                       "fullName": f"{FAMILY} Bold", "psName": "TBACaps-Bold", "version": f"Version {version}"})
    fb.setupOS2(sTypoAscender=ASCENT, sTypoDescender=DESCENT, usWinAscent=ASCENT, usWinDescent=-DESCENT,
                sCapHeight=int(lt.H), usWeightClass=700)
    fb.setupPost()
    out = HERE / "TBA-Caps.ttf"
    fb.save(out)
    print(out.name, len(order), "glyphs")
    if shutil.which("grub-mkfont"):
        for size in (14, 16, 24):
            target = HERE / f"TBA-Caps-{size}.pf2"
            subprocess.run(["grub-mkfont", "-s", str(size), "-o", str(target), str(out)], check=True)
            print(target.name)


if __name__ == "__main__":
    build()
