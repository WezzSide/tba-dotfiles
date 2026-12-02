# assets

`collection/` is the source of the `tba-zorin-*` packages: the TBA Zorin Desktop Collection 1.1.0 of
18 November 2026, with its generators, installer, tests and package builders.

## Where it came from

The source was thought lost; build 1.2 shipped `dpkg-repack` copies of the installed packages. On
2 December 2026 it was found in Dropbox at `Development/Projects/tba-zorin-final` and copied here.

- All 1,315 files under `collection/desktop/` match that folder's own `SHA256SUMS`.
- `python3 -m unittest discover -s tests` in `collection/desktop/` runs 32 tests, all passing.
- `tba-zorin-assets` built from it has the same file list and the same checksums as the installed 1.1.0-1.

Left out of the copy: the Dropbox `.git` pointer (its worktree is not on this machine), `.atlas-spool/` and
Python caches. Kept on disk but not in Git: the old `tba-zorin-assets_1.0.0-1_all.deb` under
`collection/integration/TBA-Zorin-ISO-Integration-1.0.0/packages/`.

## Changes made here

Only in `collection/integration/kit-1.1.0/`:

- All three builders take the version from `TBA_VERSION` and the maintainer from `TBA_MAINTAINER`.
- `build_defaults_deb.py` skips schema files that ElementTree cannot parse. Zorin 18 ships
  `org.gnome.Extensions.gschema.xml` with a doubled `<?`, which GLib accepts.
- `build_boot_deb.py` depends on `initramfs-tools | linux-initramfs-tool` (the 1.1.0-2 fix) and falls back to
  the system `glib-compile-resources` when the kit's pinned copy is absent.

## Building

`packaging/build-assets.sh` builds assets, boot, defaults and the metapackage into `dist/`;
`packaging/build-deb.sh` builds `tba-os-desktop`. Both take the version from `VERSION`.

Boot and defaults are generated against the running system, so they describe the Zorin release they were
built on. The boot package copies Zorin's GRUB theme and login resource from that system; a build on
Zorin 18.1 therefore differs from the 1.1.0 packages, which were built against a 17.3 image.

After changing anything under `collection/desktop/`, regenerate `SHA256SUMS` and `desktop-payload.json`
with `python3 source/release_manifest.py`; the assets builder refuses files that do not match.
