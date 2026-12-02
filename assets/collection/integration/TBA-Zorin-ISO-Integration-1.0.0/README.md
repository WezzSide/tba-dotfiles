# THE BLACK AGENCY — Zorin ISO Integration Kit

**Version 1.0.0 · 18 November 2026**

This kit embeds the existing TBA desktop collection into an extracted Zorin OS installation image. The assets are installed system-wide, and the selected appearance is supplied as desktop defaults for the image's observed Zorin session. The intended result is a personal bootable ISO that already contains the TBA collection and selects it for new users.

**The bootable ISO itself has not been built.** The original licensed Zorin OS Pro ISO is still needed. This kit contains the actual prebuilt asset package and the tool that creates defaults for that specific image.

## Included

- `packages/tba-zorin-assets_1.0.0-1_all.deb`: prebuilt system-wide asset package, approximately 84 MB.
- `build_defaults_deb.py`: inspects the extracted target image and builds a matching desktop-defaults package.
- `build_assets_deb.py`: rebuilds the asset package from the previously supplied `TBA-Zorin-Desktop-1.0.0` folder and its checksum manifest.
- `evidence/`: package verification and isolated defaults checks.
- `SHA256SUMS`: integrity manifest for the integration kit.

The existing per-user `install.sh` is for an already installed desktop. The instructions in this kit apply to the ISO build instead. No first-login script is needed for the defaults provided here.

## What the image will contain

| Component | System path / behaviour |
| --- | --- |
| All 18 wallpaper PNGs | `/usr/share/backgrounds/tba/` |
| Wallpaper chooser entries | `/usr/share/gnome-background-properties/tba.xml` |
| Three GTK and Shell theme resources | `/usr/share/themes/TBA-*` |
| Icons and cursors | `/usr/share/icons/TBA-*` |
| Event sound resources | `/usr/share/sounds/TBA/` |
| Branding, avatars, terminal presets, boot artwork, gallery | `/usr/share/tba-zorin/` |
| Gallery application launcher | `/usr/share/applications/tba-zorin-collection.desktop` |
| Selected defaults | Package-owned override under `/usr/share/glib-2.0/schemas/` |

The generated defaults select wallpaper, dark preference, GTK 3 theme, icon theme, cursor theme and sound-theme name. They remain user-overridable. The event-sounds enabled/disabled preference is inherited from the base image.

Terminal presets are available as assets. Shell styling remains an optional integration that needs its compatible User Themes extension and target testing. GTK 4/libadwaita keeps native styling. Boot artwork is embedded as reusable material; Plymouth, GRUB and GDM activation are separate work.

## Build workflow with Cubic

Cubic is a graphical custom-ISO builder for Ubuntu and Debian based systems. Use a clean Linux build environment, preferably a dedicated VM, and your own original Pro ISO. Consult its official installation instructions rather than using an unverified third-party installer:

- https://github.com/PJ-Singh-001/Cubic/wiki/About-Cubic
- https://github.com/PJ-Singh-001/Cubic/wiki/Install-Cubic

### 1. Open the original image

Create a fresh Cubic project and select the original **Zorin OS 17/18 Pro** ISO. Record the original ISO's SHA-256. Keep the source image unchanged. The exact Zorin release, image layers and installer must be inspected before promising a successful remaster.

Allow space for the original image, extracted filesystem, intermediate files and output ISO; the amount depends on the actual source image and chosen additions.

### 2. Import this kit into Cubic's virtual terminal

When Cubic reaches its Terminal page, run:

```bash
cd /tmp
```

Drag the extracted `TBA-Zorin-ISO-Integration-1.0.0` folder into the Cubic terminal and accept its copy dialog. Then run the following **inside Cubic's virtual terminal**:

```bash
cd /tmp/TBA-Zorin-ISO-Integration-1.0.0
sha256sum -c SHA256SUMS

dpkg -i packages/tba-zorin-assets_1.0.0-1_all.deb

python3 build_defaults_deb.py \
  --profile redline \
  --output-dir /tmp/tba-defaults

dpkg -i /tmp/tba-defaults/tba-zorin-defaults_1.0.0-1_all.deb

dpkg-query -W tba-zorin-assets tba-zorin-defaults
```

Cubic's virtual terminal already runs as root inside the image filesystem. These package-install commands are not intended for a normal host terminal. The Python builders themselves do not install packages or modify running desktop settings.

Use `--profile signal` or `--profile blackout` to select another initial appearance. Build into a new output directory if rebuilding: the defaults builder refuses to overwrite an existing package.

The defaults package is validated against the image from which it was generated. Install it into that same image; regenerate it for another base ISO or desktop release.

### 3. Understand the target-aware checks

The defaults builder:

1. Confirms Zorin OS 17 or 18 from the target image.
2. Requires the asset package's files to be present.
3. Reads GNOME schema XML and existing vendor overrides.
4. Inspects actual X11/Wayland session `DesktopNames` values.
5. Automatically selects only observed Zorin-specific primary identifiers, preserving exact case.
6. Compiles the proposed defaults in temporary storage with strict validation.
7. Reads effective settings with a memory backend for both individual desktop identifiers and full observed session combinations.
8. Builds the defaults `.deb`, which compiles the image schemas when installed.

It does not copy a user's dconf database, write root's desktop preferences, create a user account, or change the host desktop. If no Zorin-specific primary identifier exists, it stops. Inspect the image before supplying an explicit `--desktop-name`; generic GNOME identifiers can have a broader scope, including greeter fallback contexts.

Existing user preferences, system dconf values, and live-session initialization can override schema defaults. The live and installed sessions therefore require separate acceptance tests.

### 4. Generate the new ISO

Continue through Cubic. Keep `tba-zorin-assets` and `tba-zorin-defaults` out of any package-removal selections, including the relevant minimal-installation path.

Keep the base image's kernel, bootloader, OS identifiers and package repositories. A friendly output filename such as `TBA-OS-Zorin-Pro-<base-version>-Redline-amd64.iso` can identify the personal build without altering the system's technical identity.

Before generating the final image, copy the generated defaults-build report to your build evidence folder and remove only the temporary imported build folders you created under `/tmp`. Installed files under `/usr/share` and their package records remain.

Generate the image, then calculate its SHA-256. Placing the ZIP or `.deb` beside an ISO does not integrate it: the package must be installed into the image's root filesystem before the ISO is rebuilt.

### 5. Verify both operating modes

Use a disposable VM first:

| Test | Required observation |
| --- | --- |
| ISO boot | The image boots and reaches its live environment. |
| Live appearance | TBA background, icons, GTK 3 styling and cursors resolve correctly. |
| Installer | Installation completes with TBA packages retained. |
| New installed user | Selected defaults appear without running the old per-user installer. |
| User changes | Background and appearance remain editable. |
| Application coverage | GTK 3 is readable; native GTK 4 and sandboxed apps remain usable. |
| Boot modes | Check the firmware/Secure Boot modes required by the intended device. |
| Package removal | Removing the defaults package allows the image's original defaults to take effect for keys without user overrides. |

Cubic documents live-overlay differences for some newer Ubuntu images. That is a reason to test both modes, not proof that this particular Zorin image has that structure. Any live-only mismatch should be investigated against the actual base image rather than hidden with a blanket first-login reset.

## Validation completed for this kit

The prebuilt assets package was extracted and checked: **949 source mappings match their original hashes**, all **18 wallpaper entries resolve**, and its desktop launcher passes validation.

The defaults builder was exercised with all three profiles using isolated synthetic Zorin-session fixtures and the actual asset package. These fixtures verify session precedence, strict schema compilation, effective defaults, refusal cases and greeter fallback preservation. They are not original Zorin ISOs and do not establish successful boot or installation.

No package was installed on the build host. No operating-system image was generated or booted here.

## Personal Pro image

Use your licensed Pro image as the base. Zorin permits personal installation on multiple computers for the same individual and says sharing a personal Pro copy with other parties is not permitted:

https://help.zorin.com/docs/purchasing-zorin-os-pro/zorin-os-pro-on-multiple-computers/

## Source references

- Cubic customization and vendor-default examples: https://github.com/PJ-Singh-001/Cubic/wiki/Terminal-Page
- GSettings overrides and compilation: https://manpages.ubuntu.com/manpages/noble/man1/glib-compile-schemas.1.html
- GNOME system defaults: https://help.gnome.org/system-admin-guide/dconf-custom-defaults.html
- GLib Settings: https://docs.gtk.org/gio/class.Settings.html

## ATLAS-DOC-RECEIPT

The raw plan and validation/handoff events are included in `.atlas-spool/`. Canonical vault synchronization and mda normalization remain blocked because that environment is unavailable. No synchronized Atlas update is claimed.
