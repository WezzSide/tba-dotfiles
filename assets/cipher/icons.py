#!/usr/bin/env python3
"""TBA // Cipher app icons -> generated/icons/<palette>/tba-cipher-<app>.svg (+ 256 px PNG previews).

One tile for every app: canvas square, 1px structural frame, accent corner brackets (the HUD corners from
the wallpapers), a glyph in core ink with one accent detail. Original glyphs in the TBA style, not copies of
the apps' own logos. Grid: 256 x 256, glyph area 64..192, strokes 14 units so they survive 24 px.
Run after build.py (uses its tokens): python3 assets/cipher/icons.py
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402

APPS = ("obsidian", "terminal", "files", "claude", "codex")
SW = 14  # glyph stroke width


def tile(p, glyph):
    a, line, line2 = p["accent"], p["line"], p["line_2"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">
<rect x="8" y="8" width="240" height="240" fill="{p["canvas"]}"/>
<rect x="12.5" y="12.5" width="231" height="231" fill="none" stroke="{line2}" stroke-width="3"/>
<path d="M22 30H48M22 46H34" stroke="{line}" stroke-width="3" fill="none"/>
<path d="M8 52V8H52" fill="none" stroke="{a}" stroke-width="8"/>
<path d="M248 204V248H204" fill="none" stroke="{a}" stroke-width="8"/>
{glyph}
</svg>
'''


def glyphs(p):
    c, a = p["core"], p["accent"]
    s = f'fill="none" stroke="{c}" stroke-width="{SW}" stroke-linejoin="miter" stroke-linecap="square"'
    return {
        # faceted volcanic-glass shard: outer facet outline, inner facet lines, accent core facet
        "obsidian": f'''<path d="M128 52L182 98L170 184L128 210L86 184L74 98Z" {s}/>
<path d="M128 52L118 132L128 210M118 132L74 98M118 132L170 184" fill="none" stroke="{c}" stroke-width="7"/>
<path d="M118 132L128 60L174 102Z" fill="{a}"/>''',
        # prompt chevron with an accent block cursor
        "terminal": f'''<path d="M72 88L116 128L72 168" {s}/>
<rect x="132" y="158" width="56" height="16" fill="{a}"/>''',
        # square folder with a tab, an accent index rule on the front
        "files": f'''<path d="M60 82H110L122 96H196V180H60Z" {s}/>
<path d="M60 116H196" stroke="{c}" stroke-width="7"/>
<rect x="76" y="140" width="48" height="12" fill="{a}"/>''',
        # eight-ray square-ended spark around an accent diamond
        "claude": f'''<g stroke="{c}" stroke-width="{SW}" stroke-linecap="square">
<path d="M128 60V96M128 160V196M60 128H96M160 128H196"/>
<path d="M80 80L102 102M154 154L176 176M176 80L154 102M102 154L80 176" stroke-width="12"/></g>
<rect x="114" y="114" width="28" height="28" fill="{a}" transform="rotate(45 128 128)"/>''',
        # square braces around an accent slash
        "codex": f'''<path d="M100 70H74V186H100M156 70H182V186H156" {s}/>
<path d="M140 92L116 164" stroke="{a}" stroke-width="{SW}" stroke-linecap="square"/>''',
    }


def main():
    for key in build.TOK["palettes"]:
        p = build.palette(key)
        out = build.DIST / "icons" / key
        for app, g in glyphs(p).items():
            svg = tile(p, g)
            build.write(out / f"tba-cipher-{app}.svg", svg)
            build.png(svg, out / "png" / f"tba-cipher-{app}-256.png", 256)
        print("icons", key)


if __name__ == "__main__":
    main()
