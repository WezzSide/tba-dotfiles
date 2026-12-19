# tba-dotfiles

THE BLACK AGENCY's Zorin OS 18 setup, **TBA // OS** (Void Black). The repo holds everything that sits on
top of the artwork packages (`tba-zorin-assets`, `tba-zorin-boot`), so a new laptop is set up with one command.

## New laptop

```bash
sudo apt install ./dist/tba-zorin-assets_*.deb ./dist/tba-zorin-boot_*.deb ./dist/tba-zorin-defaults_*.deb
git clone <this repo> ~/tba-dotfiles && ~/tba-dotfiles/install.sh
pkexec ~/tba-dotfiles/system/root-setup.sh     # kitty, direnv, gh, Cubic, GRUB theme (sudo part)
```

Or install `tba-zorin-desktop`, the metapackage that pulls all four packages at one version: every account
then gets the user layer at its next login. Released packages are at
<https://github.com/WezzSide/tba-releases/releases>.
For a whole team, build an ISO: [docs/iso.md](docs/iso.md).

`./install.sh --check` shows what would change. Running it again is safe: it only fixes what's missing.

## Location

The repo lives at `~/Development/Projects/tba-os/tba-endpoints/hp-probook-i5/dotfiles/tba-dotfiles`.
`~/tba-dotfiles` and `~/Development/Projects/tba-dotfiles` are symlinks to it, and every link under `$HOME`
goes through `~/tba-dotfiles`. The final home is still open (decision D-1 in `docs/build-1.3-tasklist.md`).

After a move, repoint the two symlinks with `ln -sfn <new path>`. `./install.sh --check` fails while
`~/tba-dotfiles` does not resolve to the repo. Do not run `install.sh` without `--check` as a repair: it
reloads the desktop settings and resets the wallpaper.

## Layout

| Path | What |
|---|---|
| `home/` | Mirrors `$HOME`. `install.sh` symlinks every file into place, so editing `~/.config/...` edits the repo. |
| `dconf/` | Desktop settings, the terminal profile and the Astra Monitor colours (`dconf load`). |
| `apps/open-webui/` | TBA CSS for Open WebUI (`tba webui`). |
| `system/` | Root-only parts: `root-setup.sh`, the GRUB theme generator, the Pulse boot splash. |
| `packaging/` | `build-deb.sh` (tba-os-desktop), `build-assets.sh` (the tba-zorin packages), `test-install.sh` (install and remove in a container) and `iso-chroot.sh` (Cubic). |
| `assets/` | Source of the tba-zorin packages; see `assets/README.md`. |
| `design/v2/` | Lettering, font and boot artwork candidates; see `design/v2/README.md`. Not used by any package. |
| `presets/` | Optional app sets on top of TBA // OS. `google-microsoft.sh`: Chrome, Edge, VS Code, Google and Microsoft 365 web apps, cloud CLIs and more; see below. |
| `tools/` | `tba-tokens` (palette sync and lint), `contact-sheet` (artwork overview), `theme-shots/run` (widget gallery screenshots). |
| `preview/` | Output of the two preview tools. |
| `VERSION` | The one version all five packages are built at. |
| `home/tba-thema-plan.md` | The checklist that drove all of this. |

## Daily use

`tba help` lists everything. The most useful:

- `tba present on|off`: switches to a neutral Zorin look and mutes notifications for client screen shares.
- `tba wallpaper day|static`: Void Black that follows the time of day.
- `tba theme void-black|redline|signal|blackout`: one profile on GTK, icons, cursor, shell and wallpaper.
- `tba doctor`: encryption, backup age, dangling links and failed units in one list.
- `tba webui`: Open WebUI on top of Ollama at http://localhost:3000.
- `tba update`: apt, Flatpak, Snap, uv and the release-binary tools. A weekly timer nudges you.
- `tba boot status|pulse|classic|preview`: the boot splash.

## Google and Microsoft apps

`presets/google-microsoft.sh` installs Google and Microsoft apps. Run it as your own user; it asks for sudo.
Which apps it installs is set in `presets/google-microsoft.conf` (1 = install, 0 = skip; copy it to
`~/.config/tba/google-microsoft.conf` for your own choice). On by default: Chrome, Edge, VS Code, the
Google and Microsoft 365 web apps (as app windows of Chrome and Edge), rclone for Drive and OneDrive,
gcloud, Azure CLI, PowerShell, .NET SDK 8 and Remmina for Remote Desktop. Off by default: Android Studio,
Flutter, Google Earth Pro, teams-for-linux, SQL Server and its tools, and Intune and Defender, which only
belong on devices an employer manages.

```bash
presets/google-microsoft.sh --list                  # every app, on or off
presets/google-microsoft.sh --check                 # what would change
presets/google-microsoft.sh                         # install
presets/google-microsoft.sh --only chrome,vscode    # just these
presets/google-microsoft.sh --with flutter --without gcloud
```

Running it again is safe: installed apps are left alone and apt sources are only rewritten when they differ.
.NET stays on the Ubuntu archive: the Microsoft repo's .NET packages are pinned away
(`/etc/apt/preferences.d/tba-dotnet-ubuntu`). Web app launchers are `~/.local/share/applications/tba-pwa-*.desktop`.

## Installing on another laptop

`docs/install-runbook.md` has the checks before and after, and the way back if the boot splash breaks.

## Backups of the 1.1.0 packages

A copy of the three installed 1.1.0-1 packages, taken on 2 December 2026, is at
`dropbox:home/backups-tba-zorin/20261202/`. The source they were built from is in `assets/collection`.

## Boot files that no package lists

`/boot/grub/tba-void-pulse` and `/etc/default/grub.d/95-tba-pulse.cfg` are generated by
`system/grub/install-theme.sh`, which the `tba-os-desktop` postinst runs. `dpkg -S` does not know them, but
the package removes both when it is removed. Two boot stacks exist on purpose: `tba boot pulse|classic`.

## Passphrase prompt and Escape

With the Pulse splash, Escape at the disk passphrase prompt switches to a text view in which Plymouth 24
no longer reads the keyboard, and the console would show the keys. `system/initramfs/tba-console-echo`
(installed by `tba-os-desktop` into the initramfs) turns console echo off before Plymouth starts, so nothing
typed is shown; press Enter to get the prompt back. It turns echo on again for the `(initramfs)` rescue shell.

## Undo

- Single file: `rm` the symlink, then copy the repo file back if you want to keep it.
- Backups made during install: `*.voor-tba-dotfiles` next to the original.
- GRUB theme: `sudo rm /etc/default/grub.d/95-tba-pulse.cfg && sudo update-grub`.
- Everything from the package: `sudo apt remove tba-os-desktop`.
