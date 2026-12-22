# Installing TBA // OS on a Zorin laptop

For one machine at a time, with you at the keyboard. Written for 1.3.0~beta6 and later. The packages are at
<https://github.com/WezzSide/tba-releases/releases>; GitHub writes `~` in file names as `.`.

Two of the five packages change how the machine boots: `tba-zorin-boot` (classic splash, GRUB theme copy,
login background) and `tba-os-desktop` (Pulse splash, Pulse GRUB theme). Both rebuild the initramfs.
If the disk is encrypted, the passphrase prompt is drawn by the splash, so a broken splash can lock you out
of a working system until you boot the recovery entry.

## Before

- [ ] A backup that restores: `tba-backup list` shows a snapshot from today, or another backup you trust.
- [ ] LUKS header copy off the machine (encrypted disks only).
- [ ] A fallback kernel is installed: `ls /boot/vmlinuz-*` shows more than one.
- [ ] You know how to reach the GRUB menu (hold Shift or press Esc at power-on) and the recovery entry.
- [ ] `dconf dump / > ~/dconf-voor-tba.ini`
- [ ] `sha256sum -c SHA256SUMS` passes in the download folder.

## Install

```sh
sudo apt install ./tba-*_all.deb
~/tba-dotfiles/install.sh --check      # read what it would change
~/tba-dotfiles/install.sh              # only if the list is what you expect
```

On a machine that already has the user layer, run `tba-os-setup --refresh` instead of the two `install.sh`
lines (5.0 and later). It keeps the old `~/tba-dotfiles` next to the new one, and refuses if that folder is a
git checkout: update that one with git, then run its `install.sh`.

## First reboot

- [ ] The GRUB menu is visible for 5 seconds.
- [ ] The passphrase prompt is readable and accepts input.
- [ ] Escape shows the boot messages.
- [ ] The login screen appears and you can log in.
- [ ] Reboot once more into the recovery entry to confirm it still boots.
- [ ] `tba boot classic` and `tba boot pulse` both switch the splash.
- [ ] `tba doctor` shows no new critical line.

## If the splash is broken

1. At the GRUB menu, choose Advanced options, then the recovery entry (it boots without the splash).
2. `sudo update-alternatives --set default.plymouth /usr/share/plymouth/themes/bgrt/bgrt.plymouth`
3. `sudo update-initramfs -u && sudo update-grub`, then reboot.

## Undo everything

```sh
dconf load / < ~/dconf-voor-tba.ini
sudo apt remove tba-zorin-desktop tba-os-desktop tba-zorin-boot tba-zorin-defaults tba-zorin-assets
```

Removing the packages rebuilds the initramfs and the GRUB menu; reboot and check the prompt again.

## What has and has not been tested

Install and removal run clean in an Ubuntu 24.04 container (`packaging/test-install.sh`). No release from
1.2.1 on has been installed on a real machine or booted, so the first laptop is the test.
