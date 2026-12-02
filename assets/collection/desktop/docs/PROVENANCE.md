# Asset provenance

## Source material

The user supplied `TBA-custom-assets.zip`, containing 39 image files. `source/source-inventory.json` records each original filename, dimensions, colour mode and SHA-256 hash, plus the hash of the supplied ZIP.

Three principal references are included unchanged in `source/reference-originals/`: the skull shield, the hooded-mask wordmark and the minimal cover. Historical THE DARK AGENCY graphics were inspected but are not used as the canonical name for the new work. The entire original archive is not duplicated in this package.

## Newly created cinematic artwork

The three `wallpapers/*-cinematic.png` files were created using the built-in image-generation workflow with the supplied artwork as identity references. The original outputs are included unchanged. Complete prompts and actual versus requested resolution are in `source/IMAGE-PROMPTS.md`.

These are new interpretations of the visual identity, not replacements for or exact copies of the source logos. Blackout uses the hooded-mask family; Redline and Signal use the skull-and-shield family.

## Newly authored code-native assets

`source/build_design_assets.py` generates original geometric companion marks, icons, cursor geometry, themes, terminal profiles, WAV cues and staged boot artwork. `source/build_experience.py` generates the matching vector wallpapers and self-contained preview. Both are editable sources.

SVG text uses named installed font fallbacks, including DejaVu Sans and Liberation Sans. No font files are redistributed. GTK 3 imports the system's embedded Adwaita dark resource; the Adwaita stylesheet itself is not copied into this package. Missing desktop icons inherit the user's installed Adwaita/hicolor resources.

Application icon aliases are desktop lookup names. They do not install those applications and do not assert endorsement by their developers. The supplied brand and reference artwork remains subject to its applicable rights; this task does not independently establish the history of every source image.

## Scope of the deliverable

No Zorin ISO, Pro entitlement, paid layout, package repository, system theme binary, account credential or remote access material is included. This is an independent personal customisation collection for an existing desktop. Boot and login art is staged only. Code and editable assets are supplied for further customisation.
