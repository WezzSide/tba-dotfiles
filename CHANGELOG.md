# Changelog

All five packages (`tba-zorin-assets`, `tba-zorin-boot`, `tba-zorin-defaults`, `tba-os-desktop`,
`tba-zorin-desktop`) share the version in `VERSION`. Releases are at
<https://github.com/WezzSide/tba-releases/releases>.

## Unreleased (after 5.0.0~rc1)

- `tba-os-desktop` no longer contains `home/tba-thema-plan.md` and `system/dracut/`: notes and scripts for one
  machine, including where its backups are kept. 5.0.0~rc1 and earlier packages do contain them.
- "Purple" direction (towards Kali Purple, decided 2026-12-18/22): a fifth palette, **Purple**, is now the
  default (indigo-black, violet `#9D4EFF`). Purple loosens the Cipher rules: 4px controls, 8px panels and popovers,
  pill switches, a violet focus glow, a 38px bar and Inter for UI text (Chakra Petch stays for the bar and
  headings; needs `fonts-inter`). The other palettes keep 0px. For Purple, `tba theme cipher` also sets the
  "Console" layout (GNOME's full-width top bar with the Zorin menu; Zorin dash and taskbar off), kitty colours and a
  two-line Kali-style Starship prompt; all of it is undone by `tba theme cipher revert`.
- TBA // Defend menu (`defend/menu/`, `tba defend menu`): blue-team launchers grouped by the six NIST CSF 2.0
  functions (Govern, Identify, Protect, Detect, Respond, Recover) in the Zorin menu and as an app-grid folder.
  A launcher only shows once its tool is installed. The tools themselves come with the `tba-defend-desktop`
  package (next step); the Wazuh SOC stack goes on the ZBook via tba-beheertool.
- New package **tba-defend-desktop** (`packaging/build-defend.sh`, architecture all): nmap, arp-scan, Lynis,
  OpenSCAP + SCAP Security Guide, ufw/gufw, AppArmor utils, ClamAV, YARA, rkhunter, Wireshark/tshark, Timeshift,
  restic, TestDisk/PhotoRec (Depends); Zenmap, fail2ban, Suricata, ClamAV daemon (Recommends); USBGuard (Suggests,
  it blocks new USB devices). Installs the TBA // Defend menu system-wide and `tba-defend`
  (`tba defend status | extras | openscap`). It does not switch the firewall on (that would block tailnet
  services); `status` flags it. Install-tested in an Ubuntu 24.04 container with `--no-install-recommends`.
- kitty: `tba-colors.conf` is now included after the Void Black defaults, so a palette's colours win.
- Typography brought in line with the design system (decided 2026-12-24):
  - Interface text is **Inter** in every Cipher palette, no longer only in Purple (the others used Chakra Petch for
    everything). `tba theme cipher` sets it for each palette; needs `fonts-inter`. Chakra Petch stays for the bar
    and headings.
  - The mono is **Iosevka Nerd Font Mono**: kitty, GNOME's monospace font, the GNOME Terminal profile, KDE's fixed
    font and `tokens.json`. `tba tools` now installs it (Regular, Bold and both italics) next to JetBrainsMono Nerd
    Font, which stays as the reserve. Until `tba tools` has run, fontconfig falls back to the system mono.
  - The lock-screen clock is set in the mono: Chakra Petch's digits have ten different widths, so the time shifted
    every minute.
  - Chakra Petch Regular, Medium and SemiBold are in `assets/fonts/chakra-petch/` next to Bold (OFL).
    `tba theme cipher` copies them to `~/.local/share/fonts/tba-cipher`, and `tba-os-desktop` ships them, so the 600
    the themes ask for is a real weight instead of a faked one.
  - LibreOffice kit 1.4.0: headings, titles and slide titles in sentence case without tracking. Capitals stay for
    the agency name, labels and classifications.
  - Not changed: GRUB (still JetBrains Mono from Zorin's package; a boot screen needs a reboot test) and the
    drawings that carry JetBrains Mono as outlines.
- Mock-ups of the three layout candidates: `design/purple-1.4/` (A // Console chosen).

## 5.0.0~rc1 (unreleased)

Replaces the planned 1.3.0~rc2 and 1.4.0, which were never built. Not yet built on Zorin, installed on a machine
or boot-tested. Also contains everything under 1.3.0~rc2 below.

- Default shell theme is TBA-Redline, as in 1.3.0~rc1. GTK, icons and cursor stay on Void Black.
- Login screen: the background carries the worn v2 wordmark. `packaging/build-assets.sh` renders the PNG itself
  and stops when Inkscape is missing, where it used to fall back to the old background.
- `tba-os-desktop` carries TBA // Cipher in `/usr/share/tba-os/cipher`: `tba theme cipher [palette]` for the
  look, `tba cipher icons` for five app icons and `tba cipher libreoffice` for the templates. All optional, per
  user and reversible.
- `tba preset google-microsoft` installs the Google and Microsoft apps switched on in its conf file.
- `tba-os-setup --refresh` replaces an older `~/tba-dotfiles` after an upgrade and keeps the previous copy
  (beta 9 finding 2). It refuses to touch a git checkout.
- `packaging/release.sh` builds, tests, checksums and publishes a release from the Zorin machine.
- Android artwork (`assets/cipher/ANDROID.md`) is in the source only, not in the packages.
- TBA // Cipher desktop theme (`assets/cipher/`): the Cipher Seal / Redline design from the Obsidian theme on
  the desktop. One token file drives GNOME Shell 46, GTK 3 and GTK 4 colours in five palettes (Purple default,
  Redline, Signal, Blackout, Void Black), plus desktop, lock-screen, GRUB, Plymouth and login artwork. Preview it per user
  with `tba theme cipher [palette]`, undo with `tba theme cipher revert`. Not wired into boot or login yet.

## 1.3.0~rc2 (not released, part of 5.0.0~rc1)

Not built, installed or boot-tested yet; build it on a Zorin 18.1 machine with `packaging/build-assets.sh`.
Named rc2 because apt sorts `1.3.0~beta10` below `1.3.0~rc1`, which was built without the two fixes below.

- Login screen (VM finding 3 of beta 8): GDM gets a background without the skull shield, which sat behind the
  user list (`tools/login-background` writes `void-black-login-4k.svg`; render the PNG with Inkscape before
  building, otherwise the old background is used). `tba-zorin-boot` sets `org.gnome.login-screen logo=''` in
  `/etc/dconf/db/gdm.d/95-tba-login` to hide the Zorin logo and runs `dconf update`; not yet seen on a login screen.
- Wallpaper (finding 8): `install.sh` sets both wallpaper keys to the static Void Black image before the day
  cycle runs, so the dark key no longer names `Zorin-Dark.jpg` during the first login.
- From 7 December: while TBA BLACK VAULT (the separate `tba-black-vault` component) is active, `tba theme`
  leaves the icon theme alone and `install.sh` skips the files, fonts and dconf keys it owns. The kitty config
  includes `tba-typography.conf` last, so the BLACK VAULT terminal font wins. Without BLACK VAULT nothing changes.

## 1.3.0~beta9 (2026-12-03)

Tested in the Zorin 18.1 VM (`docs/evidence/20261203-vm-zorin181-1.3.0-beta9/`); not installed on any machine.

- Security: Escape at the Pulse passphrase prompt no longer shows what is typed. `tba-os-desktop` installs
  an initramfs script that turns console echo off before Plymouth starts and back on for the rescue shell.
  The package rebuilds the initramfs of every installed kernel, so older kernels get the fix and the Pulse splash.
  The installed 1.2.0 package on the ProBook still has the leak until this version is installed there.
- GRUB Pulse theme: the countdown reads `AUTOBOOT IN n S` instead of a literal placeholder, and the key
  legend uses plain letters instead of glyphs the font lacks.
- `tba boot status` remembers its answer until the initramfs changes (it took up to a minute every time),
  names the kernel it checked and says that other kernels were not checked.
- The day-cycle wallpapers are written about twenty times faster (163 s to 8 s for the 4K set), about 10 %
  larger. This was the slow part of the first login.
- GTK 4 themes: the icon grid in Files selects on the profile colour; it was Adwaita blue.
- `packaging/build-iso.sh` builds an installable ISO from a stock Zorin 18 ISO without Cubic; installed and
  booted in a VM with Secure Boot and encryption. The first-login setup does not run in an installer's live session.
- Removal of all five packages was tested in the VM: stock splash, GRUB and login screen return.

## 1.3.0~beta8 (2026-12-02)

Not installed or boot-tested on any machine yet.

- GTK 4 themes: all three pages of `gtk4-widget-factory` render on the profile colours. Fixed were the
  blue keyboard focus ring, the checked page button in the header bar, and the Adwaita grey of lists,
  sidebars and toolbars. Settings and Files are libadwaita and have not been checked.
- `tools/theme-shots/run` captures the three GTK 4 pages; `preview/gtk/` holds them for Void Black and Signal.

## 1.3.0~beta7 (2026-12-02)

Not installed or boot-tested on any machine yet.

- `tba theme` switches GTK, icons, cursor, shell theme and wallpaper to one profile, with `--dry-run`.
- The defaults builder can also set the cursor and icon theme on the login screen (`TBA_GREETER=1`); the
  released package is built without it.
- `docs/install-runbook.md`, and a CI workflow that is ready but has never run.
- Design candidates only: a GRUB theme on the tokens and the lettering, and three more glyphs in TBA Caps.

## 1.3.0~beta6 (2026-12-02)

Not installed or boot-tested on any machine yet.

- GTK 3 themes: no more Adwaita blue on checked checkboxes and radios, active notebook tabs, the selected
  calendar day, links and focused entries; text views, toolbars and menu bars are dark. All four profiles.
- GTK 4 themes: real widget rules. Before, only named colours were set and plain GTK 4 applications stayed
  blue throughout.
- `tools/theme-shots/run` renders the widget galleries with a theme in a container; results in `preview/gtk/`.

## 1.3.0~beta5 (2026-12-02)

Not installed or boot-tested on any machine yet.

- `tba wallpaper day` picks the wallpaper variant that fits the display: 4K, 16:10, ultrawide or portrait.
- `tba screenshot-sheet` writes the contact sheet when run from the repo.
- Design candidates, not used by any package: the full alphabet of the lettering, the full-name lockup,
  the TBA Caps font with two GRUB fonts, replacement images for the Pulse boot splash, and the login logo.

## 1.3.0~beta4 (2026-12-02)

Not installed or boot-tested on any machine yet.

- Fixed: the symbolic icons shipped since 1.1.0 were drawn as strokes, and GTK's recolouring filled them
  in, so "information" showed as a solid disc and "warning" as a solid triangle. They are now outlines.
- File-type icons: 41 names in `scalable/mimetypes`, so Files uses the pictograms too.
- Alias icons and cursors are symbolic links in the package instead of copies.
- 44 new symbolic status icons for the top bar and quick settings: wifi levels, wired, bluetooth off,
  volume, battery levels with charging, brightness, microphone, camera, airplane mode, VPN, night light,
  keyboard and notifications off.

## 1.3.0~beta3 (2026-12-02)

Not installed or boot-tested on any machine yet.

- Application icon coverage: 174 of the 185 visible launchers on the ProBook get a TBA icon, up from 38.
- Sixteen new pictograms (64 in total): sheet, slides, pen, brush, cube, film, mic, key, map, printer,
  sliders, type, weather, rss, remote and clipboard.

## 1.3.0~beta2 (2026-12-02)

Not installed or boot-tested on any machine yet.

- Six new cursor shapes: help, context menu, copy, alias, cell and vertical text.
- The `wait` cursor is animated.
- `tools/contact-sheet` writes `preview/contact-sheet.png` for a visual check of the artwork.
- A logotype candidate is in `design/v2/logotype`; no surface uses it yet.

## 1.3.0~beta1 (2026-12-02)

Not installed or boot-tested on any machine yet.

- Void Black uses the TBA OS 2.0 tokens: canvas `#050608`, accent `#FF1744`, status `#43F05D`. This covers
  the GTK, shell, icon and cursor themes, branding, boot artwork and wallpapers of that profile.
- Void Black wallpapers and lock-screen artwork are rendered with a dithered gradient, which removes the
  banding. They are about 5 MB each instead of 350 KB.
- Icon themes inherit `ZorinGrey-Dark` before Adwaita.
- The collection launcher uses the icon name `tba-zorin`.
- The sound theme has 18 cues instead of 6: an error cue and eleven short system events are new.
- Cursor files include a 64 px size for HiDPI displays.
- The assets package ships `PACKAGES.md`, `COMPATIBILITY.md` and `IMAGE-PROMPTS.md`.
- The boot package takes its colours, wordmark and login background from the source tree.
- `tba doctor` runs the workstation check, which now covers dangling user-layer links, the backup timer
  and the age of the last backup. `tba --version` prints the version.
- Unchanged: the blue-grey neutrals in the GTK and shell stylesheets, which wait for a visual review, and
  the Pulse boot splash and Pulse GRUB theme.

## 1.2.1 (2026-12-02)

First build from source. Published as a pre-release; not installed or boot-tested.

- The collection source was recovered and is in `assets/collection`; `packaging/build-assets.sh` builds from it.
- `tba-zorin-defaults` exists as a package, generated and checked against Zorin OS 18.1.
- New metapackage `tba-zorin-desktop`.
- `tba-zorin-boot` is generated against Zorin OS 18.1 and depends on `initramfs-tools | linux-initramfs-tool`.
- `tba-os-desktop` no longer ships `docs/` or `assets/`.
- `install.sh --check` fails when `~/tba-dotfiles` does not resolve to the repo.
- `tba-backup` covers `~/Development/Projects/tba-os`, without VM and ISO images.

## 1.2.0 (2026-11-19)

`tba-os-desktop` 1.2.0 with `tba-zorin-assets` 1.1.0-1 and `tba-zorin-boot` 1.1.0-1 and 1.1.0-2, the last
three as `dpkg-repack` copies of the installed packages.
