# VM test of 1.3.0~beta9 on Zorin OS 18.1 (3 December 2026)

Same VM as the beta 8 test (`tools/vm-test/run`: Secure Boot, LVM on LUKS, kernel 7.0.0-44, 1280×800).
The beta 9 packages were copied in from `dist/` (not from a release) and installed over beta 8 with
`sudo apt install ./tba-*_1.3.0~beta9_all.deb`. This run covers findings 1, 2, 5 and 6 of the beta 8 test
and the removal that test left out.

## Finding 1: the passphrase after Escape

Cause: Plymouth 24.004 has a built-in text view only in the `two-step` plugin (the stock splash). With a
`script` theme such as Pulse, Escape switches to the old text view, Plymouth stops reading the keyboard and
the console echoes the keys (`01`). The kernel option `plymouth.use-legacy-input` does not change that (`02`).

Fix: `system/initramfs/tba-console-echo`, installed by `tba-os-desktop` as an initramfs script. In `init-top`
it turns console echo off before `plymouthd` starts; in `panic` it turns it back on for the rescue shell.

| Check | Result | Evidence |
|---|---|---|
| Type, Escape, type again at the Pulse prompt | Nothing typed after Escape is shown | `03`, `04` |
| Enter in the text view | The Pulse prompt returns and reports a bad passphrase; the right one then unlocks | `05` |
| Rescue shell (`break=mount`) | Typed commands are visible | `07` |
| Same, with the `panic` script running before Plymouth's | Typed commands were invisible; fixed by ordering it after `plymouth` | `06` |
| Text login on tty3 after boot | The user name is echoed (checked with the script before it was packaged) | no screenshot kept |

Still true after the fix: in the text view Backspace and a second Escape do nothing; Enter is the way back.

## Other results

| Check | Result | Evidence |
|---|---|---|
| GRUB countdown label | Shows `AUTOBOOT IN 3 S`; the key legend has no missing glyphs | `08` |
| Upgrade from beta 8 | apt installs all five without errors | `09` |
| Removal of all five packages | Stock splash, stock GRUB settings and the Zorin login screen are back; no TBA files left in `/usr`, `/boot` or the initramfs | `10`, `11`, `12` |
| Reinstall after removal | All five install again | `13` |
| Container install and removal | Passes | `../20261203-container-install-1.3.0-beta9.log` |

## Found

1. Removal leaves `~/tba-dotfiles`, its links and the dconf settings in the account, so the session still
   names TBA themes that are gone. `docs/install-runbook.md` has the dconf undo; nothing removes the links.
2. An upgrade does not refresh `~/tba-dotfiles` in existing accounts: it is copied once at first login. Fixes
   in the user layer (`tba boot status`, the day-cycle speed-up) reach an account only after
   `tba-os-setup` is re-run by hand from a fresh copy.
3. Reinstalling a package with the same version number is silently skipped by apt; two beta 9 builds were
   only picked up with `--reinstall`.

## Not covered

Findings 3 (login screen), 4 (Files) and 8 (dark wallpaper key) of the beta 8 test, `tba boot classic`, a
first login on beta 9 (the day-cycle timing was measured on the host: 163 s to 8 s for the 4K set), a second
encrypted disk that is unlocked after the initramfs, Settings, sounds, 1920×1080, suspend, and an upgrade
from the installed 1.1.0-1/1.2.0 packages.
