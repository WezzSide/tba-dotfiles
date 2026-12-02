# Build and validation record

**Release:** THE BLACK AGENCY Zorin Desktop Collection 1.0.0  
**Date:** 18 November 2026  
**Build host:** Debian GNU/Linux 13 (trixie)  
**Status:** Package checks passed within the scopes below; live Zorin acceptance pending.

## Executed checks

| Check | Observed result | Scope |
| --- | --- | --- |
| Installer safety suite | **26 tests passed**, exit code 0 | Temporary user directories and a mocked settings backend; backup, restore, later edits, profile changes, injected failures, interruption recovery, locks and optional features. |
| Independent installer review | Two reproduced defects fixed and retested | Retain installed assets when a preserved wallpaper setting may still reference them; report post-commit cleanup failures truthfully. |
| Shell entry points | `bash -n` exit code 0 | Syntax of `install.sh` and `uninstall.sh`. |
| Three actual-package dry runs | **3 passed** | Redline, Signal, Blackout; no user data or state directories created. Five available settings planned per profile at the validation snapshot. |
| Python source | Parsed | AST checks of packaged Python sources. |
| SVG files | **651 parsed** | All packaged SVG XML, including vector wallpapers and cursor sources. |
| PNG files | **84 decoded** | Generated artwork, high-resolution exports, cursor source previews, branding, boot images and three preserved originals. |
| Original references | **3 SHA-256 matches** | Included reference files match their hashes in the supplied archive inventory. |
| Icon theme indices | **3 valid** | Referenced directories and metadata sections exist. |
| Xcursor files | **180 decoded by libXcursor** | 24/32/48 px images and valid hotspots; wait/progress shapes are static. |
| Terminal presets | **3 JSON palettes and 3 TOML files parsed** | GNOME Terminal schema contract and Starship syntax. Kitty/Foot files are supplied as presets, not launched in this environment. |
| Event sounds | **6 valid WAVs** | Stereo 44.1 kHz, durations 0.65–1.3 s, conservative peak levels. |
| GTK 3 CSS | **0 parser errors across 3 themes** | GTK 3.24.49 parser only; headless missing-screen warnings are recorded separately. |
| Preview JavaScript | Syntax passed | The complete embedded script was checked with Node. |
| Preview embedded artwork | **36 data payloads validated** | PNG decoding and SVG XML; all three profile data sets present. |
| Preview resources | No external resource URLs | The delivered HTML embeds its images and styles. |
| Visual asset review | Inspected | Three image-generated cinematic originals and a rendered contact sheet covering vector desktop, ultrawide, portrait, lock-screen, icon-catalogue and splash artwork. |

The dry-run file counts in the JSON evidence are a snapshot taken before the final catalogue, validation documentation and integrity manifest were added. Subsequent additions are documentation/metadata files; they do not change the installer logic or asset content. Final archive contents are enumerated by `SHA256SUMS`.

## Unexecuted or blocked checks

- **Live Zorin deployment:** no Zorin GNOME session is available in this build environment. No actual desktop settings were applied. `doctor` correctly reports this host as an unconfirmed target.
- **Live GNOME Shell rendering:** the optional stylesheet is a version-sensitive prototype. Review panel, menus, overview, dialogs and notifications on the exact installed release.
- **GTK 3 visual rendering:** the parser check had no GDK screen. It does not establish every application's final layout.
- **GTK 4/libadwaita:** no custom GTK 4 theme is applied or claimed.
- **Full browser preview rendering:** the bundled Playwright browser was absent. The system Chromium executable could not launch because socket creation was denied. The HTML was checked structurally and its assets validated, but no rendered-browser or interaction success is claimed.
- **Boot/GDM/encryption:** only artwork is supplied. No machine startup, bootloader, initramfs, authentication prompt or login-manager integration was attempted.

## Evidence files

- `evidence/release-check.json`
- `evidence/installer-tests.txt`
- `evidence/shell-syntax.txt`
- `evidence/dry-run-results.json`
- `evidence/host-doctor.json`
- `evidence/visual-system-check.json`
- `evidence/gallery-check.json`
- `asset-catalog.json`

Use `docs/DEPLOYMENT-ROADMAP.md` for the remaining actual-machine acceptance steps. Asset branding and passing unit tests do not constitute a security-hardening claim.
