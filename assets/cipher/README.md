# TBA // Cipher desktop theme

The Cipher Seal / Redline design (Design Study 03, 2026-12-09) on the Zorin 18 desktop, matching the
TBA Cipher Obsidian theme. Rules: 0px radius, 1px lines, no shadows, no gradients, dark only, Chakra Petch,
posture colours that never change with the palette.

**One place for values:** `tokens.json`. Same palette, posture and font values as the Obsidian theme's token
block. Anything not formally decided is listed under `assumed` there.

## What `build.py` generates (in `generated/`, committed)

| Output | Use |
|---|---|
| `themes/TBA-Cipher` (Redline), `TBA-Cipher-Signal`, `-Blackout`, `-Void-Black` | GNOME Shell 46 stylesheet (imports Zorin's own full stylesheet, then the Cipher overrides), GTK 3 theme on Adwaita dark, GTK 4 / libadwaita colours, `index.theme` |
| `wallpapers/cipher-<palette>-{4k,ultrawide,16x10,portrait}.png` | Desktop: seal, cipher rings with the brand digest, grid, HUD corners |
| `wallpapers/cipher-<palette>-lock-4k.png` | Lock screen: mark kept low so the GNOME clock stays clear |
| `boot/<palette>/grub-1920x1080.png`, `plymouth-background-1920x1080.png`, `seal-256/512.png` | Boot artwork only. Nothing wires it into GRUB or Plymouth yet |
| `gdm/<palette>/logo-core-256.png` | Login-screen logo artwork only |
| `preview/desktop-<palette>.{html,png}` | Mock-ups for review (`preview.py`); not screenshots of GNOME |

Rebuild: `pip install cairosvg`, Chakra Petch and JetBrains Mono installed, then
`python3 assets/cipher/build.py && python3 assets/cipher/preview.py`.

## App icons

`icons.py` draws Obsidian, Terminal, Files, Claude and Codex as one family (canvas tile, 1px frame, accent
HUD corners, core-ink glyph with one accent detail; original glyphs, not the apps' logos) into
`generated/icons/<palette>/`. `install-icons.sh [palette]` points the launchers at them (absolute `Icon=`
path, existing launchers backed up, system launchers copied to `~/.local/share/applications` first) and adds
a `Codex` launcher (kitty). `install-icons.sh --revert` undoes it.

## Try it (user level, reversible)

```bash
assets/cipher/install-user.sh redline --dry-run   # show what changes
assets/cipher/install-user.sh redline             # or signal | blackout | void-black; add --icons for TBA icons + cursor
assets/cipher/install-user.sh --revert            # back to the exact settings from before the first apply
```

Or `tba theme cipher [palette]` / `tba theme cipher revert`. The installer copies the theme to
`~/.local/share/themes`, the wallpapers to `~/.local/share/backgrounds/tba-cipher`, and sets the GTK theme,
shell theme (User Themes extension), desktop and lock wallpaper. It saves the old values once to
`~/.local/state/tba-cipher/backup.tsv`. It never touches boot, GRUB, Plymouth, GDM or `~/.config/gtk-4.0`.

## Android (Pixel 10 Pro)

`android.py` + `android-iconpack.sh` make phone wallpapers (1280 x 2856, home + lock), 23 phone icons in the
same tile and a sideloadable icon pack APK per palette, into `generated/android/`. Stock unrooted Pixel; the
icons need Lawnchair because Pixel Launcher has no icon-pack support. Steps and caveats: [ANDROID.md](ANDROID.md).

## Not done yet (deliberately)

- **System-wide themes:** `tba-os-desktop` ships Cipher in `/usr/share/tba-os/cipher` and `tba theme cipher`
  copies it per user. It is not in `tba-zorin-assets`, whose kit checks a fixed manifest and wallpaper count.
- **Boot / login wiring:** GRUB theme, Plymouth script and GDM logo for Cipher. System-level, needs a
  reboot test with Wes at the keyboard (LUKS + Secure Boot).
- **Seal lettering:** the seal SVGs are the 2026-12-09 study with DejaVu outlines, not yet rebuilt with
  Chakra Petch; silhouette and lettering still wait for acceptance.
- **Icons:** five app icons exist; the rest of the icon and cursor theme is still the 1.1 TBA set.

## LibreOffice

`libreoffice/` holds the Cipher house style for LibreOffice as one extension (`TBA-Cipher.oxt`): Writer
templates (standard TBA document as the default for new documents, letter, memo, report, blank), Calc (sheet, invoice, blank default), an Impress deck plus a start deck as the default, the
`TBA-Cipher.soc` palette, the "TBA Cipher" application colour scheme and the brand fonts as defaults for new
documents. Documents use the R4 `paper` profile (print); the deck is dark Redline. Install with
`libreoffice/install.sh`, undo with `--revert`. Details in `libreoffice/README.md` (Dutch).
