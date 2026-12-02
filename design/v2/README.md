# design/v2

Identity work for build 1.3, following `docs/graphics-agent-brief.md`. **Status: a candidate, not accepted.**
Nothing here is used by any package, wallpaper or boot surface yet.

## logotype/

`build_logotype.py` draws "TBA // OS" as outlined paths; every file in the folder is its output
(`--check` fails if they differ). No font is involved: T, B, A, O, S and the slashes are constructed.

| File | Brief item |
|---|---|
| `primary.svg`, `primary.png`, `primary@2x.png` | A1 primary (120 and 240 px cap height) |
| `compact.svg` + PNGs, `stacked.svg`, `mono-white.svg`, `mono-black.svg`, `outline.svg` | A2 variants |
| `hinted-16/24/32/48.png` and `-compact` | A3: redrawn per size with stems, bars and advances on whole pixels |
| `primary-detail.svg` | A4: baseline rule with ticks, registration cross, serial line (group `detail`) |

`preview/logotype-sheet.png` shows all of them on the canvas colour.

### Decisions

- **Colours** come from `tokens.json`: ink `#E5E7EB`, slashes `#FF1744`. The brief's `#ff1a1a` on `#0a0a0a`
  predates the palette decision of 23 November.
- **Radius system:** terminals and stem ends 12 % of the stem; bowl corners (B, O, S) 62 % of the stem;
  inner corners sharp. The brief asks for 12 % everywhere; at that value O and S read as rectangles.
- **Ink traps** at the T joints and the B's middle junction, cut at 45°, 10 % of the stem. None on the A.
- **Slashes** lean 7 across per 18 down, measured from the crack in `mark.svg`.
- **Stencil break:** one, in the crossbar of the A, 3.2 % of the cap height, at the slash angle.
- **Hinted stems:** 3, 4, 6 and 9 px at 16, 24, 32 and 48 px cap height.

### Spacing, in units on a 700-unit cap height

| Value | Units |
|---|---|
| Stem / horizontal bar | 132 / 118 |
| Tracking | 150 (0.21 of the cap height) |
| Space on each side of `//` | 290 |
| Slash thickness / white between slashes | 112 / 88 |
| Kerning T-B, B-A, O-S | −26, −34, −6 |
| Kerning A-/ and /-O | −70, −92 (primary only; compact uses plain tracking) |

## logotype/, continued: the full name

`fullname.svg` sets THE BLACK AGENCY on one line and `lockup.svg` puts the shield beside two lines (A5).
Both leave the stencil break out, because the name has two As and the brief allows one break.
Previews: `preview/fullname.png`, `preview/lockup.png`.

## fonts/

`build_font.py` builds **TBA Caps** (`TBA-Caps.ttf`) from the same glyph constructions, and `TBA-Caps-16.pf2`
and `TBA-Caps-24.pf2` for GRUB (A6). 48 glyphs: A to Z, 0 to 9, `/ . - _ : ( )`, the arrows ↑ ↓ and ›, and a
space. Lowercase letters map to the capitals. The tracking is built into the advance widths, half on each side.
Previews: `preview/glyph-set.png` (the outlines) and `preview/font-sample.png` (text set with the built
font from 64 down to 12 px). `fonts/LICENSE.md` explains the open licence question.

### Not done

- Acceptance. Nothing here has been judged by anyone but the generator's author.
- Hand kerning beyond the pairs in the logotype; the font has no kerning table.
- A Plymouth sprite sheet, and the animated variants.
- Every surface in the brief's §5: wallpapers, lock screen, Plymouth, GRUB and GDM still show JetBrains Mono.
  The GRUB fonts exist as files only; no theme uses them.
