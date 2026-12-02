# Repository Guidelines

## Project structure

This collection supplies three desktop profiles for Zorin OS. `profiles.json` maps each profile ID to its wallpaper and theme. The user-local installer lives in `scripts/tba_desktop.py`, with its safety tests in `tests/test_installer.py`.

Edit the artwork generators in `source/` when changing generated assets. Preserve the reference images in `source/reference-originals/`. Desktop assets are grouped by component in `branding/`, `wallpapers/`, `icons/`, `themes/`, `terminal/`, `sounds/`, and `boot/`. For ISO work, consult the guide in `integration-kit/`. The `build/` directory holds staged USB contents, inspection results, and local backups.

## Development commands

Run these commands from the repository root. The installer requires Python 3.10 or later.

- `python3 source/build_design_assets.py --vectors-only` regenerates design assets while skipping PNG and Xcursor exports. Omit the flag for full exports with Inkscape and Pillow.
- `python3 source/build_experience.py --wallpapers --gallery` renders wallpaper PNGs with Inkscape and rebuilds the offline preview. Use `--gallery` alone to rebuild the preview from existing artwork. Open `START-HERE.html` in a browser to inspect it.
- `python3 scripts/tba_desktop.py doctor` reports host compatibility. On Zorin, preview an installation as your normal desktop user with `python3 scripts/tba_desktop.py install --profile redline --dry-run`.

## Style and naming

Use four-space indentation and `snake_case` for Python functions. Keep installer dependencies in the standard library. Use the profile IDs `redline`, `signal`, and `blackout` in filenames and CLI arguments. Follow existing asset names such as `signal-vector-4k.svg` and theme names such as `TBA-Signal`.

## Testing

Run `python3 -m unittest discover -s tests -v`. Name test methods `test_<behavior>` and use the suite’s temporary directories and fake settings backend for installer changes. For visual changes, check each affected profile in the preview. Record any live GNOME checks separately with the Zorin version tested.

## Commits and pull requests

Git history is unavailable in this checkout. Use short, imperative commit subjects such as “Preserve wallpaper settings during restore.” In a pull request, identify affected profiles, list the checks run, and include a preview screenshot for artwork changes. Keep local ISO images and USB backups out of patches.
