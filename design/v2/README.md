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

`build_font.py` builds **TBA Caps** (`TBA-Caps.ttf`) from the same glyph constructions, and `TBA-Caps-14.pf2`,
`-16.pf2` and `-24.pf2` for GRUB (A6). 54 glyphs: A to Z, 0 to 9, `/ . , ' - + _ : · ( ) [ ]`, the arrows ↑ ↓ and ›, and a
space. Lowercase letters map to the capitals. The tracking is built into the advance widths, half on each side.
Previews: `preview/glyph-set.png` (the outlines) and `preview/font-sample.png` (text set with the built
font from 64 down to 12 px). `fonts/LICENSE.md` explains the open licence question.

## plymouth/

`build_plymouth.py` writes drop-in replacements for all 50 images of the Pulse theme, with the same file
names and pixel sizes as `system/plymouth/tba-void-pulse` (D1). Text images are reset in the lettering,
pixel-fitted at 10 to 18 px cap height; the other images keep their drawing and move from `#ff1a1a` to
`#FF1744`. The set is 96 KiB. `tba-void-pulse.script` is the theme script with the background on `#050608`
and the prompt colours on the tokens; nothing else in it changed. The stage numbers read `0X01` because the
font is caps-only.

**Not tried:** the theme has not been previewed with `tba boot preview` or booted. Copying these files over
`system/plymouth/tba-void-pulse` changes the boot splash and the passphrase screen at the next initramfs
build, so that step waits for you.

## grub/

`build-theme.py` is `system/grub/build-theme.py` with the colours from `tokens.json` and every label and menu
entry in TBA Caps (D4). Its output is here: `background.png`, the menu pieces, `theme.txt`, the two `.pf2`
fonts the theme names, and `mock.png`, which draws a sample menu on the background. The terminal font stays
JetBrains Mono because the console needs a full character set. The timeout is still a plain bar.

**Not tried:** GRUB has never rendered this theme. Installing it means replacing the generator in `system/grub`
and running `install-theme.sh`, which rewrites the boot menu.

## gdm/

`boot-wordmark.png` (400×72) and `boot-wordmark@2x.png` for the login screen logo (part of D5).

### Not done

- Acceptance. Nothing here has been judged by anyone but the generator's author.
- Hand kerning beyond the pairs in the logotype; the font has no kerning table.
- A Plymouth sprite sheet for live text (the password prompt still uses Ubuntu Mono), the motion in D2,
  and the animated variants.
- Every surface in the brief's §5 still shows JetBrains Mono on the machine. Replacements exist as files for
  Plymouth, GRUB and the GDM logo; the wallpapers and the lock screen have none yet.
