# VM test of 1.3.0~beta8 on Zorin OS 18.1 (3 December 2026)

A clean Zorin OS 18.1 Core install in QEMU/KVM (`tools/vm-test/run`): UEFI with Secure Boot on, LVM on
LUKS (`vgzorin`), kernel 7.0.0-44 with 6.17.0-20 as fallback, display 1280×800. The five packages were
downloaded from the beta 8 release files, checked against `SHA256SUMS` and installed with
`sudo apt install ./tba-*_1.3.0.beta8_all.deb`. The files here are numbered in the order of the test.

## Passed

| Check | Evidence |
|---|---|
| apt installs all five packages without errors | `03-apt-install.log`, `04-post-install-state.txt` |
| GRUB menu is visible for 5 seconds with the Pulse theme | `05-grub-pulse.png` |
| Passphrase prompt on the Pulse splash is readable and accepts input | `06`, `07` |
| The disk unlocks and the login screen appears | `12-login-screen.png` |
| First login applies the user layer; GTK, icons, cursor, shell theme and sounds are TBA | `14`, `15`, `20` |
| `tba --version`, `tba theme status`, `tba boot status`, `tba doctor`, `install.sh --check` run | `16-tba-commands.txt` |
| Advanced options, the recovery entry and its menu | `21`, `22`, `23` |
| The fallback kernel boots; its initramfs keeps the stock splash | `24-old-kernel-prompt.png` |

## Found

1. **Escape at the passphrase prompt shows the passphrase in clear text** with the Pulse splash
   (`10`, `11`). With the stock splash the text prompt hides the input (`26`). After Escape, Backspace
   has no effect and a second Escape does not return to the splash.
2. **GRUB Pulse theme**: the countdown label shows the literal `@TIMEOUT_NOTIFICATION_MIDDLE@`, and the
   clock and arrow glyphs are missing from the font (`05`). At 800 px height the fourth entry of the
   advanced menu runs into the key legend (`21`).
3. **Login screen**: the background mark sits behind the user list and the Zorin logo is still shown
   under it (`12`).
4. **Files** selects items in Adwaita blue (`18-files.png`); the GTK 3 updater dialog is on the accent.
5. **First login is slow**: `tba wallpaper day` inside `install.sh` used about two minutes of CPU, and the
   setup took about four minutes before `os-setup.done` was written.
6. `tba boot status` takes about a minute, because it lists the whole initramfs.
7. Only the newest kernel's initramfs is rebuilt, so the fallback kernel keeps the stock splash. That is
   useful as a fallback, but `tba boot status` does not say so.
8. The desktop wallpaper key `picture-uri-dark` still names `Zorin-Dark.jpg` until the day cycle has run.

## Not covered

Removal of the packages, `tba boot classic`, Settings, sounds, a 1920×1080 display, suspend, and an
upgrade from the installed 1.1.0-1/1.2.0 packages, which is what the ProBook would do.
