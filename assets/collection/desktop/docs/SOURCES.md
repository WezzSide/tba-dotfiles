# Platform sources

Official sources checked on 18 November 2026. These establish platform behaviour and design decisions. They do not establish successful installation of this theme on the user's computer.

| Source | Purpose |
| --- | --- |
| [Zorin OS technical details](https://zorin.com/os/details/) | Current 18.1 and 17.3 release families, Ubuntu bases, GNOME Core/Pro versus XFCE Lite. |
| [Zorin: Third-party themes](https://help.zorin.com/docs/system-software/third-party-themes/) | User-local theme directories, Zorin Appearance selection, Zorin-specific libadwaita opt-in, sandboxed-app limits. Last-modified date shown: 14 October 2025. |
| [Freedesktop: Icon Theme Specification](https://specifications.freedesktop.org/icon-theme/latest/) | `index.theme` format, scalable icons, inherited theme lookup and fallback. |
| [GNOME: User Themes extension](https://extensions.gnome.org/extension/19/user-themes/) | User-directory shell-theme support and version-specific Shell compatibility. |
| [Zorin: Third-party GNOME Shell extensions](https://help.zorin.com/docs/system-software/install-third-party-gnome-shell-extensions/) | Supported extension-management interface and stability caveat. |
| [Libadwaita: Styles and Appearance](https://gnome.pages.gitlab.gnome.org/libadwaita/doc/1-latest/styles-and-appearance.html) | Dark appearance and per-application style-manager behaviour. This is current upstream documentation, not a claim that every API exists in older Zorin builds. |
| [Zorin: Terms of Service](https://zorin.com/legal/terms/) | Distinguishes website terms from individual software-package licences; points to installed package copyright files. |

## Primary-source decisions

- Package custom assets separately from the operating system.
- Detect available settings on the target instead of inferring them from a Zorin version label alone.
- Keep GTK 3 and shell styling optional.
- Preserve native GTK 4/libadwaita dark styling until a separate compatible theme is tested on the target system.
- Make no claim of a licensed, bootable, redistributed, or hardware-tested Zorin Pro image.

## User-supplied sources

`TBA-custom-assets.zip` contains the visual references supplied for this task. The build inventory records those inputs separately from newly created derivatives. Branding preference comes from the user's request for THE BLACK AGENCY; a reference image using a different historical agency name does not change the requested name.
