# THE BLACK AGENCY · Zorin Desktop Collection

**Version 1.1.0 · 18 November 2026**

A coordinated, editable desktop collection built from the identity in your supplied `TBA-custom-assets.zip`: dark surfaces, skull-and-shield branding, precision linework, and restrained red or cyan accents. Includes a reversible user-local installer for an existing **Zorin OS 17/18 GNOME Core or Pro** installation.

**Start with `START-HERE.html`.** Open it in a browser to compare Redline, Signal Cyan and Blackout, switch between cinematic and vector wallpapers, inspect the sample desktop, and save individual cinematic wallpapers. This preview is self-contained and uses no network resources. The windows and clock in it are illustrative.

## The four profiles

| Profile | Accent | Character |
| --- | --- | --- |
| **Redline** | `#FF1744` | Signature black-and-red identity, machined skull shield and controlled crimson light. |
| **Signal Cyan** | `#27F3FF` | Smoked crystal, optical highlights and a precise cyan accent. |
| **Blackout** | `#C1C7D0` | Dark titanium, hooded-mask cinematic artwork, silver companion marks and quiet surfaces. |

All profiles share Void Black `#050608`, Carbon `#121317`, and light text `#E5E7EB`.

Void Black is the default profile. It uses a 4K vector wallpaper, near-black surfaces, a red focus accent and green status colours.

## What is included

| Component | Delivered files and coverage |
| --- | --- |
| Cinematic wallpapers | **3 original PNGs**, one per profile, each **1672 × 941**. Newly generated from your supplied identity references and preserved unchanged. |
| Vector desktop wallpapers | **12 PNGs + 12 editable SVGs**: three profiles at **3840 × 2160**, **3440 × 1440**, **1920 × 1200**, and **2160 × 3840**. |
| Lock-screen artwork | **3 PNGs + 3 SVGs** at **3840 × 2160**. Artwork for manual use; lock-screen integration is not forced. |
| Brand identity | Three sets of transparent companion marks, wordmarks, horizontal lockups, avatars, and icon catalogues in SVG/PNG. Includes design tokens. |
| Icons | **64 distinct pictograms** in each colourway, expanded to **1360 theme SVG files** through desktop/application aliases and symbolic variants. Missing icons inherit from Adwaita/hicolor. |
| Cursors | **3 cursor themes**, with **20 distinct shapes**, 24/32/48/64 px images and standard aliases. **288 Xcursor files** across the four themes. `wait` is animated; `progress` is static. |
| Application styling | Three optional GTK 3 themes built on the desktop's embedded Adwaita dark widget base. |
| Shell styling | Three optional GNOME Shell styles. These are version-sensitive prototypes pending a live target-system check. |
| Terminal presets | GNOME Terminal, Kitty, Foot and Starship configurations in all three palettes: **12 configuration files**. |
| Sounds | **18 original stereo WAV cues**: login, logout, messages, completion, information, warning, error and twelve short system events. Quiet by design. |
| Boot artwork | Four 1920 × 1080 static splash compositions and transparent boot emblems, with SVG sources. Supplied as artwork only. |
| Installation | Doctor, dry run, profile switching, optional layers, tracked backups, selective restore and interrupted-operation recovery. |
| Documentation and source | Brand guide, compatibility notes, installation guide, deployment roadmap, image prompts, reproducible asset builders, integrity manifest and evidence. |

The cinematic PNGs are **not native 4K**. Exact high-resolution exports are supplied through the separately drawn vector wallpapers. Image dimensions are recorded in the asset catalogue.

## Apply the base profile

Extract the ZIP and open a Terminal **inside the `TBA-Zorin-Desktop-1.1.0` folder**. Run as your normal desktop user:

```bash
python3 scripts/tba_desktop.py doctor
bash install.sh --profile redline --dry-run
bash install.sh --profile redline
```

Substitute `signal` or `blackout` for another profile. The base installation selects your wallpaper, icon theme and native dark preference, and adds a launcher for the local collection. It copies the collection into your user account and records the original values for restoration.

**Do not run with `sudo`.** The installer rejects root execution and requires an active GNOME session for application. Python 3.10+ and `gsettings` must already be installed; it downloads no dependencies.

### Optional application, terminal and sound styling

```bash
bash install.sh --profile redline --gtk3 --terminal --sounds --dry-run
bash install.sh --profile redline --gtk3 --terminal --sounds
```

`--terminal` creates and selects a separate GNOME Terminal profile; it does not rewrite shell startup files. `--sounds` selects the event-sound theme while preserving whether event sounds are currently enabled.

The Shell layer is a separate opt-in:

```bash
bash install.sh --profile redline --shell --dry-run
bash install.sh --profile redline --shell
```

This requires a compatible **User Themes** extension already installed and enabled. The installer does not install or enable it. Review the shell appearance on your exact Zorin release before relying on it.

### Select cursors and avatars

After installing your chosen profile, use **Zorin Appearance → Themes → Other** to select the matching cursor theme where the interface exposes that choice. The selected theme's cursor files are installed alongside its icons. The installer does not change your cursor preference automatically.

Choose `branding/<profile>/avatar-512.png` manually in your account-picture settings. This also preserves your existing account photograph unless you choose to replace it.

### Switch or restore

```bash
bash install.sh --profile signal --dry-run
bash install.sh --profile signal
python3 scripts/tba_desktop.py status
bash uninstall.sh --dry-run
bash uninstall.sh
```

Repeat optional flags when switching any optional layer. Omitting them preserves the optional layer already in use. Original pre-installation values remain the restoration baseline.

Later user edits are preserved and reported. If a changed desktop setting may still refer to installed assets, restoration retains those assets until the conflict is resolved. Read `docs/INSTALLATION.md` for exact backup, conflict and recovery behaviour.

## Design and platform boundaries

This release supplies the actual assets and installer for a personalised Zorin desktop. It does not contain a bootable ISO, an operating-system installation, a Pro licence, a desktop upgrade, or a tested boot/login theme.

The four themes ship a GTK 4 stylesheet and Zorin’s native libadwaita opt-in. Guest visual validation is pending. Flatpak and Snap apps may retain their own styling. Choose your preferred desktop layout in Zorin Appearance. Void Black is the default and uses a 4K vector wallpaper. Pass --wallpaper cinematic with Redline, Signal or Blackout for the original artwork.

The original ZIP contained both historic **THE DARK AGENCY** graphics and newer **THE BLACK AGENCY** graphics. New work uses the name you requested, **THE BLACK AGENCY**. The three principal reference originals in `source/reference-originals/` are byte-for-byte copies; the complete original 39-file inventory and hashes are in `source/source-inventory.json`. The small SVG shield is a newly drawn companion, not an exact vector trace.

## Validation

- **26 installer safety tests passed**, using temporary files and a mocked settings backend.
- SVG, PNG, theme metadata, terminal profiles, cursor binaries and WAV assets were checked.
- GTK 3 CSS parsed with zero errors; there was no graphical GDK screen for a live rendering test.
- Generated cinematic images and a rendered vector/icon/splash contact sheet were visually inspected.
- The preview's JavaScript syntax and all embedded image payloads were checked. Full browser rendering was blocked by the build environment's Chromium socket restriction; no browser-interaction test pass is claimed.
- **No live Zorin desktop has been changed or tested.** Final acceptance on your hardware remains pending.

See `docs/VALIDATION.md` and `evidence/` for exact scope and results.

## Navigate the package

- `wallpapers/`: backgrounds, aspect-ratio variants and lock-screen artwork.
- `branding/`: identity assets, avatars and icon catalogues.
- `icons/`: the three icon/cursor themes.
- `themes/`: GTK 3 and optional GNOME Shell styling.
- `terminal/`: GNOME Terminal, Kitty, Foot and Starship presets.
- `sounds/`: original event cues and sound-theme metadata.
- `boot/`: staged splash/boot emblem artwork.
- `docs/`: installation, design, compatibility, roadmap, validation and source notes.
- `source/`: editable builders, generation prompts and original-reference provenance.

Rebuild code-native assets with `python3 source/build_design_assets.py`; use `--vectors-only` if you do not have the optional rendering dependencies. Rebuild the wallpaper exports and local preview with `python3 source/build_experience.py --wallpapers --gallery`. Full rendering requires Inkscape and Pillow. These developer commands regenerate artwork; they do not install the desktop theme.

## Official platform references

- [Zorin OS technical details](https://zorin.com/os/details/)
- [Zorin third-party themes](https://help.zorin.com/docs/system-software/third-party-themes/)
- [GNOME User Themes](https://extensions.gnome.org/extension/19/user-themes/)

The release is an independent personal customisation collection. No Zorin endorsement or security certification is asserted.
