# Brief: TBA // OS identity, version 2 (graphics agent)

**Client:** THE BLACK AGENCY. Contact: wesley@bolk.dev
**Machine:** ASUS ZenBook, Zorin OS 18 (GNOME Shell 46, Wayland), 1920×1080 panel, LUKS-encrypted
**Date:** 19-11-2026
**Integration:** the setup agent (Claude Code) on this laptop. You deliver files; it wires them into the system. See §8.

---

## 1. The job in one paragraph

TBA // OS is the agency's own desktop edition of Zorin OS. It uses one style everywhere: **Void Black**,
a near-black canvas with a single hot-red accent and a terminal-green status colour. The artwork works,
but the **"TBA // OS" wordmark is currently set in plain JetBrains Mono Bold** and reads as a placeholder.
Your main task is a custom, high-end **"TBA // OS" logotype** based on the type reference below. Build it
as a small system: static, compact, mono-line and **animated** variants. Then roll it out to every
surface where the name appears (§5), adding dynamic elements wherever the platform allows them (§6).
A secondary task is to tighten the visual system around it: palette consistency and the details of
the boot splash, GRUB and wallpapers.

The bar is **professional product identity**, the level of a premium hardware or security vendor's
boot and lock screens. That means no generic "hacker" clichés, no Matrix rain and no stock glitch
presets. Restraint, precision and a few details that reward a close look.

---

## 2. Type reference (the core of this brief)

![reference](brief-assets/type-reference.png)
Enlarged: `brief-assets/font-ref-6x.png`. Comparison with installed fonts: `brief-assets/font-compare.png`.

What the reference shows, and what to keep:

- **All caps, bold, squared geometric grotesk.** C, S, O and D have flattened sides and tight, squarish
  counters, close to the Eurostile / Microgramma family but less extended.
- **Wide tracking**, about 0.18 to 0.22 em, with even spacing and generous word gaps.
- **Muted rose ink** (`#b99ca0`) on canvas `#0a0a0a`. In the logo, primary text is `#e5e7eb` and the
  `//` carries the accent `#ff1a1a`.
- It reads like an interface label, not a display face: calm, engineered, legible at 11 px.

Of the installed fonts, **Space Grotesk Bold** is closest in weight and rhythm; Michroma is too wide
and too thin. Good OFL starting points to evaluate: *Chakra Petch SemiBold/Bold*,
*Saira (Semi Condensed) Bold*, *Space Grotesk Bold*, *Rajdhani Bold*. **The deliverable is custom
lettering, not a font choice.** Start from one of these, then draw the logotype as outlines and change it:

### 2.1 Required lettering details ("high skilled, advanced")
1. **Squared bowls with machined corners.** Use a consistent outer radius (about 12 % of stem width)
   and sharp inner corners, the look of milled aluminium. Every curve uses the same radius system.
2. **Ink traps / notches** where strokes meet (inside of A, B, S), cut at exactly 45°. Visible at
   200 px and up; they should vanish into the shape at 24 px.
3. **The `//` is the signature element.** Two parallelograms at the same angle as the shield's crack
   (measure it in `mark.svg`). They are slightly thinner than the stems, in accent red, and
   optically centred on the cap height, not the baseline.
4. **One deliberate stencil break.** A single hairline gap of about 4 % of cap height in exactly one
   letter (suggestion: the crossbar of the **A**, or the **B**'s middle junction), echoing the crack in
   the skull. Only one.
5. **Optical kerning by hand.** Correct T-B, B-A, A-/ and /-O optically, and give the space around
   `//` its own value. Document the final spacing in units.
6. **Micro-detail layer, used only at large sizes (≥ 600 px wide):** a hairline baseline rule with
   tick marks, a tiny registration cross, and a 6 pt monospaced serial line under the wordmark,
   such as `TBA//OS · BUILD 1.2 · VOID BLACK · <studio coordinates, ask the client>`. These elements must be optional
   layers.
7. **Pixel-fitted small sizes.** Make separate hand-hinted versions for **16, 24, 32 and 48 px
   cap-height** with stems on whole pixels. They are needed for GRUB (bitmap) and the panel.

### 2.2 Variants to deliver
| Variant | Use |
|---|---|
| `primary`: TBA // OS, with optional tagline "THE BLACK AGENCY" in the reference style | boot, lock, wallpaper |
| `compact`: TBA//OS without spaces | small surfaces, favicon text, panel |
| `stacked`: shield above the wordmark, locked proportions | GDM, splash, avatar |
| `mono`: one colour, no accent (white and black) | screen shares, print, embossing |
| `outline`: 1 px stroke version | HUD overlays, animations |
| `animated`: see §6 | Plymouth, kitty banner, web |

Keep the full-name lockup "THE BLACK AGENCY" (`branding/void-black/lockup.svg`, `wordmark.svg`)
consistent: set it in the same lettering system, or propose a weight-matched companion.

---

## 3. Brand system (fixed: use these values)

| Token | Hex | Role |
|---|---|---|
| canvas | `#0a0a0a` | every background |
| accent | `#ff1a1a` | the one red: `//`, selection, focus, active |
| status | `#00ff41` | "ok / armed / running" only, never decoration |
| text | `#e5e7eb` | primary text |
| muted | `#b99ca0` | secondary text (the reference colour) |
| dim | `#5a4e50` | hints, inactive |
| border | `#31191c` | hairlines, tracks |
| selection | `#1a0d0f` / `#3a1014` | selected row / strong selection |
| warn | `#ffbd66` | warnings |
| error | `#ff526f` | errors |

**Inconsistencies to fix (please propose corrected files):**
- `START-HERE.html` uses accent `#ff1744` and bg `#050608`. Unify to the tokens.
- The packaged shell CSS (`/usr/share/themes/TBA-Void-Black/gnome-shell/gnome-shell.css`) uses
  blue-grey surfaces (`#131820`, `#394250`, `#252B35`). They should be warm neutrals derived from
  the tokens (border `#31191c`, selection `#1a0d0f`).
- The terminal ANSI palette (`terminal/*-void-black.*`) has cyan as colour 6 replaced by red, which
  is fine. Review it for consistency with the tokens.

Lettering font for UI text stays **Inter** (system UI) and **JetBrains Mono / JetBrainsMono Nerd Font** (terminal).

---

## 4. Asset inventory (everything you have)

All source files are on this laptop. Everything under `/usr/share` belongs to package
`tba-zorin-assets` 1.1.0 / `tba-zorin-boot` 1.1.0. The rebuilt `.deb`s are in `~/tba-dotfiles/dist/`.
Everything under `~/tba-dotfiles` is the git repo the setup agent maintains.

### 4.1 Brand
| File | Size | Notes |
|---|---|---|
| `/usr/share/tba-zorin/branding/void-black/mark.svg` / `mark-512.png` | 512² | the shield with the cracked skull: **the master symbol, do not redraw its silhouette** |
| `…/wordmark.svg` / `wordmark-1520.png` | 1520×256 | "THE BLACK AGENCY" + "PERSONAL DESKTOP EDITION", DejaVu Sans Bold |
| `…/lockup.svg` / `lockup-1320.png` | 1320×380 | mark + two-line name |
| `…/avatar.svg` / `avatar-512.png` | 512² | user avatar |
| `…/icon-catalogue.svg` / `.png` | 1200×1000 | icon set overview |
| `/usr/share/tba-zorin/START-HERE.html` | n/a | collection overview page (fix the tokens) |
| Other styles: `branding/{blackout,redline,signal}`, `boot/{blackout,redline,signal}` | n/a | **out of scope**: Void Black only |

### 4.2 Wallpapers (`/usr/share/backgrounds/tba/`)
| File | Size |
|---|---|
| `void-black-vector-4k.png` | 3840×2160, has "TBA // OS" bottom-left |
| `void-black-vector-16x10.png` | 1920×1200 |
| `void-black-vector-ultrawide.png` | 3440×1440 |
| `void-black-vector-portrait.png` | 2160×3840 |
| `void-black-lockscreen-4k.png` | 3840×2160 |

The day cycle is generated from `void-black-vector-4k.png` by `~/tba-dotfiles/home/.local/libexec/tba/wallpaper-day.py`
(night, dawn, day, dusk by brightness and red boost; GNOME cross-fades). Current result: `brief-assets/wallpaper-moods-current.png`.

### 4.3 Boot chain
| Surface | Files | Format constraints |
|---|---|---|
| **Plymouth "TBA Void Pulse"** (active) | `~/tba-dotfiles/system/plymouth/tba-void-pulse/`: 52 PNGs + `tba-void-pulse.script` (440 lines) | see §7.1 |
| Plymouth classic | `/usr/share/plymouth/themes/tba-void/` | static fallback, low priority |
| **GRUB "Void Pulse"** (active) | generator `~/tba-dotfiles/system/grub/build-theme.py`, installed to `/boot/grub/tba-void-pulse/`. Mock-up: `brief-assets/grub-current-mock.png` | see §7.2 |
| GDM login logo | `/usr/share/tba-zorin/boot/void-black/boot-wordmark.png` (400×72) | static PNG |
| Boot art sources | `/usr/share/tba-zorin/boot/void-black/`: `background`, `boot-mark`, `boot-wordmark`, `splash` (SVG + PNG) | |

Pulse Plymouth images that contain lettering (all must be redone in the new type):
`wordmark.png` (273×63, "TBA // OS"), `tagline.png` (233×22), `lock-title.png` (185×26, "VAULT LOCKED"),
`lock-sub.png`, `mode-{shutdown,reboot,updates,upgrade,firmware,resume}.png` (≈130–261×26), `mode-sub.png`,
`stage-{0..5}.png`, `stage-active-{0..5}.png` (≈134–181×24), `stage-id-{0..5}.png` (37×24, "0x01"…),
`ok.png`/`busy.png`/`wait.png` (71×24), `hud-tl.png` (287×21), `hud-br.png` (241×21).
Non-text graphics: `mark.png` 200², `glow.png` 420², `glitch.png` 240×200, `corners.png` 268², `scan.png`,
`sweep.png` 1920×160, `bar-*.png`, `entry.png` 440×46, `lock.png`, `bullet.png`, `cursor.png`, `rec.png`, `tick.png`, `mask.png`.

### 4.4 Desktop and apps
- GTK/Shell themes: `/usr/share/themes/TBA-Void-Black/` (gtk-2/3/4, gnome-shell). Complete shell theme the setup agent made: `~/tba-dotfiles/home/.local/share/themes/TBA-Void-Black-Shell/`
- Icons and cursor: `/usr/share/icons/TBA-Void-Black/` (has `cursor-source/`)
- Sounds: `/usr/share/sounds/TBA/`
- Terminal: `/usr/share/tba-zorin/terminal/` (kitty, foot, gnome-terminal, starship). Kitty is the default terminal.
- Terminal banner: `~/tba-dotfiles/home/.local/bin/tba-banner`. In kitty it shows `mark-512.png` as a real image (kitty graphics protocol, 22×11 cells); elsewhere it shows chafa block art.
- Open WebUI CSS: `~/tba-dotfiles/apps/open-webui/custom.css`
- Taskbar monitor (Astra Monitor) colours: `~/tba-dotfiles/dconf/astra-monitor.ini`

---

## 5. Every place "TBA // OS" appears (replace all)

1. Wallpaper `void-black-vector-*` (4 aspect ratios) and the lock screen, baked into the PNG
2. Plymouth Pulse `wordmark.png` (+ `tagline.png`), plus the lock/mode/stage labels in the same type system
3. GRUB background (currently drawn by `build-theme.py` in JetBrains Mono Bold), plus the GRUB menu font (§7.2)
4. GDM logo `boot-wordmark.png` / `.svg`
5. `boot/void-black/splash.svg`, `boot-wordmark.svg` (font-family JetBrains Mono today)
6. Terminal banner header (ANSI text; it can't change font, but in kitty it **can** show a rendered image: deliver a 1-line wordmark PNG at 2× cell height)
7. Open WebUI name "TBA // AI": optional matching lockup as SVG

---

## 6. Dynamic elements (where they are possible, and how)

Be realistic per platform. Ideas are welcome, but they must work on that surface:

| Surface | What can move | Ask |
|---|---|---|
| **Plymouth** (script plugin, ~50 fps, sprites with position/opacity/scale/rotation, image swapping) | anything you can express as sprite frames or per-frame transforms | **Wordmark reveal:** a scan line uncovers the letters left to right over ~600 ms (frame strip or mask sprite). The `//` then strikes in with a 2-frame red flare. During boot, a slow "breathing" glow on the `//` only (period 2.4 s, opacity 0.55 to 1). A rare micro-glitch on the wordmark at most every ~7 s: a 2-frame horizontal slice offset of ≤ 6 px, no RGB split. On shutdown, the reverse wipe. |
| **kitty banner** (graphics protocol supports animated images) | short animated PNG/GIF, plays once | A 1-second "boot" of the wordmark at banner size (≤ 300 KB), ending on the static frame. It must look fine as a still in other terminals. |
| **Web** (`START-HERE.html`, Open WebUI) | SVG + CSS | Animated SVG of the wordmark (stroke draw-on of the `outline` variant, then fill, then `//` pulse) with `prefers-reduced-motion` respected. Also export as Lottie JSON if your toolchain allows. |
| **Wallpaper** | only GNOME cross-fades between stills | Design the 4 day moods properly instead of the current brightness tweak: night (glow almost out, red embers), dawn, day, dusk (strongest glow). Same composition and same wordmark position, so the cross-fades look intentional. |
| **GRUB** | static, except the timeout progress bar | Make the timeout bar part of the design (an HUD scale with ticks). Nothing else moves. |
| **GDM / lock screen** | static | Static, but with the micro-detail layer from §2.1.6. |

Motion language, used the same way everywhere: **scan line → reveal → red strike → steady breathe**.
Easing cubic-bezier(.2,.8,.2,1). No bounces and no rotation of the mark.

---

## 7. Technical constraints (they will bite otherwise)

### 7.1 Plymouth
- The base layout is **1080p**. Every image is scaled by `sc = H/1080` at load. Deliver at **2×** (2160p)
  only if you also tell the setup agent to change `load()` to divide by 2; otherwise deliver at 1×.
- PNG with alpha only. Keep the whole theme **under ~2 MB**: it goes into the initramfs.
- Text rendered at runtime (password prompt, messages) uses `Image.Text(…, "Ubuntu Mono 13")`. That's the
  only live text. If you want your lettering there too, it has to be a glyph sprite sheet (A–Z, 0–9, symbols)
  and the setup agent will write a small renderer.
- Frame strips: one PNG per frame, named `name-0000.png …`. Say how many frames and at what fps.
- The LUKS password screen must stay legible at 768p and 4K.

### 7.2 GRUB
- PNG backgrounds, scaled to the screen. Panel is 1920×1080; design at that size.
- Fonts are **bitmap `.pf2`** made with `grub-mkfont` from a TTF/OTF at fixed sizes. If you want the new
  lettering in the menu, deliver it as an **OTF/TTF with at least A–Z, 0–9 and `/ . - _ : ( ) ↑ ↓ ›`**
  so it can be converted. Otherwise it stays JetBrains Mono.
- 9-slice selection pieces: `select_w.png`, `select_c.png`, `select_e.png` (height 44).
- The background generator (`build-theme.py`) draws the text with PIL. Either deliver a finished
  1920×1080 background PNG **without** the menu, or deliver the wordmark PNG and the agent composites it.

### 7.3 General
- Masters as **SVG with outlined paths** (no live fonts) plus PNG exports. Include the editable source
  (Figma link, `.afdesign` or `.ai`) if you have one.
- Every new font must be **OFL or otherwise free to embed and redistribute**. It ships inside a
  `.deb` and an ISO for team laptops. Include the licence file.
- The mark's silhouette and the palette tokens are fixed. The crack angle drives the `//` angle.
- No trademarks or lookalikes of other OS vendors' boot screens.

---

## 8. Deliverables and handoff

Put everything in **`~/tba-dotfiles/design/v2/`** with this structure, and the setup agent integrates it:

```
design/v2/
  README.md                 what's in here, decisions, spacing units, motion specs (durations/fps)
  logotype/                 primary|compact|stacked|mono|outline .svg  + PNG @1x/@2x, + hinted 16/24/32/48 px PNGs
  logotype/animated/        reveal frames (PNG strip), kitty banner anim (.png/.gif), web .svg (+ .json Lottie)
  fonts/                    OTF/TTF for GRUB conversion (if any) + LICENSE
  plymouth/                 drop-in replacements with the SAME filenames as §4.3, plus new frame strips
  grub/                     background-1920x1080.png (no menu), select_*.png, notes
  wallpapers/               void-black-{4k,16x10,ultrawide,portrait,lockscreen}.png + day moods night|dawn|day|dusk (4k)
  gdm/                      boot-wordmark.png 400×72 (+ @2x)
  web/                      START-HERE.html token fix, open-webui lockup
  tokens.json               the palette from §3 (+ any additions, justified)
  preview/                  a contact sheet of every surface + one 10 s screen recording of the Plymouth sequence (mock is fine)
```

The setup agent will: swap the files into `system/plymouth`, `system/grub`, the wallpaper generator and the
package (`tba-os-desktop` 1.3.0), update `tba-void-pulse.script` for the new animations, regenerate
`.pf2` fonts, test Plymouth live in a window (`tba boot preview`) and check GRUB on reboot.

---

## 9. Acceptance

- [ ] The wordmark is recognisably in the reference style (squared, bold, tracked) yet clearly custom: the `//`, the stencil break and the machined corners show at large sizes.
- [ ] Clean at 16 px cap height (GRUB, panel) and at 4K (wallpaper), checked at 100 % zoom.
- [ ] One motion language across Plymouth, kitty and web. The Plymouth sequence runs ≤ 50 fps with no visible stutter in `tba boot preview`.
- [ ] Every surface in §5 is replaced. There is no JetBrains Mono "TBA // OS" anywhere.
- [ ] Contrast: text ≥ 4.5:1 on canvas (muted `#b99ca0` on `#0a0a0a` passes; dim `#5a4e50` is for decoration only).
- [ ] Plymouth theme ≤ 2 MB. Fonts carry redistribution licences.
- [ ] Palette inconsistencies in §3 have corrected files.
