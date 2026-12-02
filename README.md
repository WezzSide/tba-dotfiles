# tba-dotfiles

THE BLACK AGENCY's Zorin OS 18 setup, **TBA // OS** (Void Black). The repo holds everything that sits on
top of the artwork packages (`tba-zorin-assets`, `tba-zorin-boot`), so a new laptop is set up with one command.

## New laptop

```bash
sudo apt install ./dist/tba-zorin-assets_1.1.0-1_all.deb ./dist/tba-zorin-boot_1.1.0-1_all.deb
git clone <this repo> ~/tba-dotfiles && ~/tba-dotfiles/install.sh
pkexec ~/tba-dotfiles/system/root-setup.sh     # kitty, direnv, gh, Cubic, GRUB theme (sudo part)
```

Or install `dist/tba-os-desktop_1.2.0_all.deb`: every account then gets the user layer at its next login.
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
| `packaging/` | `build-deb.sh` (tba-os-desktop) and `iso-chroot.sh` (Cubic). |
| `home/tba-thema-plan.md` | The checklist that drove all of this. |

## Daily use

`tba help` lists everything. The most useful:

- `tba present on|off`: switches to a neutral Zorin look and mutes notifications for client screen shares.
- `tba wallpaper day|static`: Void Black that follows the time of day.
- `tba webui`: Open WebUI on top of Ollama at http://localhost:3000.
- `tba update`: apt, Flatpak, Snap, uv and the release-binary tools. A weekly timer nudges you.
- `tba boot status|pulse|classic|preview`: the boot splash.

## Undo

- Single file: `rm` the symlink, then copy the repo file back if you want to keep it.
- Backups made during install: `*.voor-tba-dotfiles` next to the original.
- GRUB theme: `sudo rm /etc/default/grub.d/95-tba-pulse.cfg && sudo update-grub`.
- Everything from the package: `sudo apt remove tba-os-desktop`.
