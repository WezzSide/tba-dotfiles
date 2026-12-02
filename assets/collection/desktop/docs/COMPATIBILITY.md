# Compatibility and validation boundary

Researched: 18 November 2026. Release: THE BLACK AGENCY Desktop 1.0.0.

## Intended platform

This is a customisation and asset package for an existing Zorin installation. It does not contain an operating-system image, a Zorin Pro licence, paid desktop layouts, or an upgrade between Zorin editions.

| System | Official base and desktop | Package scope |
| --- | --- | --- |
| Zorin OS 18 / 18.1 Core or Pro | Ubuntu 24.04 LTS; GNOME Shell | Primary intended desktop family; run `doctor` on the actual machine before applying. |
| Zorin OS 17 / 17.3 Core or Pro | Ubuntu 22.04 LTS; GNOME Shell | Intended compatibility family; individual installed schemas and extension availability determine optional features. |
| Zorin OS Lite / Pro Lite | XFCE | Artwork is reusable; the GNOME configuration installer is not an XFCE installer. |
| Other Linux desktops | Varies | Use individual artwork and configuration files manually; automatic installation is not claimed. |

Zorin's current technical page identifies 18.1 as the latest release and lists the supported 17.3 series. These facts describe the platform, not a live test of this package. [Zorin technical details](https://zorin.com/os/details/)

## Appearance layers

| Layer | Package behaviour | Actual-machine verification |
| --- | --- | --- |
| Wallpaper | Local PNG backgrounds and a reversible desktop-background selection. | Check scaling on each monitor and the dark appearance. |
| Icons | User-local SVG theme with inherited fallback icons. | Check Files, menu, dock and the apps you use most. Some apps supply their own icons. |
| Dark preference | Request the desktop's dark colour scheme when the matching setting exists. | Apps with their own appearance preference may behave differently. |
| GTK 3 | Optional `--gtk3` application theme. | Check menus, dialogs, selection, focus and disabled controls. |
| GNOME Shell | Optional `--shell`; requires an available, enabled User Themes extension and its settings. | Verify panel, quick settings, notifications and overview. Shell styling is sensitive to installed versions and extensions. |
| GTK 4 / libadwaita | Native dark styling; this release does not force an unvalidated GTK 4 stylesheet. | GTK 3 styling must not be presented as full GTK 4 coverage. |
| Terminal | Optional `--terminal` GNOME Terminal profile; standalone terminal presets supplied separately. | Inspect readability and apply the matching preset in your chosen terminal. |
| Sounds | Optional user sound-theme setting. | Playback depends on desktop/app sound-event support and your sound settings. |
| Boot, login and lock presentation | Creative artwork is supplied where present; user-local installation does not replace boot/login components. | Boot and login integration need separate machine-specific work. |

Zorin documents local theme installation under `~/.local/share/themes` and icon/cursor themes under `~/.local/share/icons`, with selection in **Zorin Appearance → Themes → Other**. It warns that third-party theme compatibility can vary. [Zorin third-party themes](https://help.zorin.com/docs/system-software/third-party-themes/)

### GTK 4 and libadwaita: the Zorin-specific distinction

Zorin 17 and newer provide a native libadwaita theming patch. Its documented opt-in requires a compatible GTK 4 theme, a `gtk-4.0/.libadwaita` marker, and extensive testing. This package deliberately does not claim that coverage or add that marker. Sandboxed apps may retain their own styling. [Zorin third-party themes](https://help.zorin.com/docs/system-software/third-party-themes/)

The desktop's dark preference is the conservative baseline. Libadwaita apps can follow that preference, but can also set an application-specific appearance. [Libadwaita styles and appearance](https://gnome.pages.gitlab.gnome.org/libadwaita/doc/1-latest/styles-and-appearance.html)

### Shell themes and layouts

The official User Themes extension loads shell themes from the user directory and publishes different versions for different GNOME Shell releases. The installer checks availability instead of fetching or enabling extensions. [GNOME User Themes](https://extensions.gnome.org/extension/19/user-themes/)

Select your preferred licensed Zorin desktop layout in Zorin Appearance. Layout choice is separate from this package's colour and asset profiles. Third-party extensions can affect performance and stability; Zorin provides Extension Manager as the supported interface for managing them. [Zorin extension guidance](https://help.zorin.com/docs/system-software/install-third-party-gnome-shell-extensions/)

## What validation establishes

The package can be checked for valid file formats, missing references, installer argument handling, isolated backup/restore behaviour, and dry-run safety in the build environment. Those checks do not prove that a Zorin desktop, Wayland session, display driver, lock screen or login manager rendered the theme successfully.

A successful build is therefore **package validation**, with **Zorin desktop acceptance pending** until it is applied and inspected on the intended machine. Consult the package validation report for the exact executed checks and results; no hardware installation is implied.

For first application, use the default profile first and add optional GTK 3, shell, terminal or sound changes individually. This keeps any visual incompatibility easy to identify and reverse. If an application appears incorrect, restore its prior appearance setting or use the package's restore command.

## Distribution scope

The deliverable contains customisation materials, not a remastered Zorin Pro ISO. The supplied reference ZIP is user-provided material; its original third-party rights have not been independently established. New assets should retain the accompanying provenance notes.

Any future redistribution of an operating-system image requires checking the actual included software and licences. Zorin states that software terms are specified per package, commonly in `/usr/share/doc/<package>/copyright`; its website terms are not a blanket operating-system licence. [Zorin terms](https://zorin.com/legal/terms/)
