# TBA // OS — Reboot handoff (2026-11-23)

Purpose: everything needed to reboot now and resume afterwards, with no context from the chat.
Companion to `tba-thema-plan.md` (the checklist). This file is the state, the order of work and the rescue paths.

---

## 0. TL;DR

- **Rebooting now is safe.** The boot chain is untouched: still `initramfs-tools` + `cryptsetup-initramfs`, passphrase prompt at boot, Secure Boot off, no TPM enrolment. Nothing in the dracut switch has been run.
- A reboot is useful anyway: it applies the GNOME/zsh/font changes (re-login) and gives you a clean visual check.
- After the reboot, tell Claude: **"apply"** to run dracut stage 1, or work through section 5 first.
- Stage 2 (TPM2 + PIN) only happens **after you enable Secure Boot** in the BIOS, because the TPM binding (PCR 7) changes when Secure Boot is toggled.

---

## 1. System state (verified earlier in the session)

| Item | State |
|---|---|
| OS | Zorin OS 18.1 (Ubuntu 24.04), GNOME |
| Kernels | 7.0.0-43-generic (running), 6.8.0-149-generic (fallback, keep it) |
| Disk | LUKS2 on `/dev/nvme0n1p3`, LVM `vgzorin` inside |
| crypttab | `nvme0n1p3_crypt UUID=0aa27762-dd73-4f67-954e-cecd3caa5052 none luks,discard` |
| Initramfs | initramfs-tools + cryptsetup-initramfs (unchanged) |
| TPM2 | present at `/dev/tpmrm0`, no keyslot enrolled |
| Secure Boot | disabled |
| Shell | zsh 5.9 + Oh My Zsh, starship, atuin, mise, direnv, fzf-tab, JetBrainsMono Nerd Font |
| Package managers | apt, flatpak, snap, brew, nix, cargo, pipx, nvm/npm, distrobox, docker |
| sudo | passwordless (user added the sudoers line) |

## 2. Done

- Installers: flatpak/Flathub, snap, brew, nix, cargo, distrobox, pipx, docker, nvm.
- zsh migration: `~/.zshrc` (old one saved as `~/.zshrc.pre-omz.bak`), TBA shell layer `~/.config/tba/shell.zsh`.
- Dotfiles repo moved to `~/projects/tba-dotfiles`; `~/tba-dotfiles` is a compat symlink; `install.sh` has been run (`--check` for a dry verification).
- gitleaks pre-commit hook (global `core.hooksPath`, chains to repo-local hooks; `SKIP_GITLEAKS=1` bypasses once).
- tmux TBA status bar, MOTD (`/etc/update-motd.d/05-tba`), battery (works).
- Git identity: `WezzCore <wesley@bolk.dev>`, SSH commit+tag signing configured (`~/.ssh/id_ed25519_signing.pub`, passphrase-protected, `allowed_signers` created).
- **Backups**
  - restic over rclone to Google Drive: repo `rclone:gdrive:tba-backup/zenbook`, password file `~/.config/restic/password` (you confirmed the password is stored safely elsewhere), snapshot `819e64d7`, `check` OK.
  - Daily systemd user timer `tba-backup.timer` (12:30 + up to 15 min random, `Persistent=true`), retention 7 daily / 4 weekly / 6 monthly.
  - Command: `tba-backup {setup|init|run|check|list|restore}`.
- **LUKS header + boot files on the Ventoy USB**: `/media/gebruiker/Ventoy/TBA-OS-Backup-20261123/luks-header/` (header image, crypttab, fstab, grub, both initrds). Checksum and UUID were verified.
- **Local pre-dracut backup**: `/boot/initrd-backup-initramfs-tools/` (both initrds, crypttab, fstab, grub, grub.cfg).
- dconf backup: `~/dconf-voor-install-20261123.ini`.
- Prepared (not run): `dist/tba-zorin-boot_1.1.0-2_all.deb` (Depends `initramfs-tools | linux-initramfs-tool`, so dracut does not remove the TBA packages), `system/dracut/01-switch-to-dracut.sh`, `02-enroll-tpm-pin.sh`, `README.md`.

## 3. Not done / open

| # | Item | Blocked on |
|---|---|---|
| 1 | Dracut stage 1 | your "apply" + a reboot test |
| 2 | Enable Secure Boot | you, in the BIOS (after stage 1 works) |
| 3 | TPM2 + PIN enrolment (stage 2) | Secure Boot enabled |
| 4 | Fresh LUKS header copy to the USB after stage 2 | stage 2 (new keyslot changes the header) |
| 5 | `~/luks-header.img` (root-owned, 0400) — shred or keep | your explicit decision; the shred was blocked by the permission classifier and not retried |
| 6 | Include the LUKS header in the Google Drive backup? | your decision (see 6) |
| 7 | First signed commit | you (GUI passphrase prompt appears) |
| 8 | `codex`, `gemini`, `aider` logins | you (interactive) |
| 9 | Visual check after re-login | you (after this reboot) |
| 10 | Krita + OBS theme confirmation | you (open both apps; preselection is unverified) |
| 11 | Ideas from the Ventoy TBA build | optional, nothing imported yet |

## 4. Reboot procedure

1. Save work; close apps. (No backup is running now unless it is 12:30 — check `systemctl --user list-timers tba-backup.timer`.)
2. `systemctl reboot`
3. At the boot prompt, type your **LUKS passphrase** as usual.
4. Log in. If anything looks wrong, GRUB → **Advanced options** → `6.8.0-149-generic`.

### Post-reboot sanity check

```sh
uname -r                                  # expect 7.0.0-43-generic
echo $SHELL; zsh --version                # zsh 5.9
~/projects/tba-dotfiles/install.sh --check
systemctl --user list-timers tba-backup.timer
tba-backup list | tail -3
mokutil --sb-state                        # expect: SecureBoot disabled
```

Visual check (item 9): terminal shows the TBA banner and starship prompt with icons (Nerd Font), black canvas `#0a0a0a`, red accent `#ff1a1a`, green status `#00ff41`. tmux status bar and MOTD on a new login shell.

## 5. Recommended order after the reboot

1. Items 7–10 (user-only, no risk): first signed commit, tool logins, Krita/OBS.
2. Decide items 5 and 6 (header file).
3. **Stage 1 — dracut** (say "apply"):
   `sudo ~/projects/tba-dotfiles/system/dracut/01-switch-to-dracut.sh`
   - Checks backups exist, installs `dracut` + the repacked `tba-zorin-boot 1.1.0-2`, writes `/etc/dracut.conf.d/90-tba-luks.conf` (`hostonly=yes`; modules systemd crypt lvm dm plymouth tpm2-tss), builds the initrd for the running kernel, verifies cryptsetup + crypttab inside it, runs `update-grub`.
   - Only the **running** kernel (7.0.0-43) gets a dracut initrd; the 6.8.0-149 fallback keeps its initramfs-tools initrd on purpose.
   - Reboot, type the passphrase. If it boots, stage 1 is proven.
4. **Enable Secure Boot** in the BIOS (your step). Boot again, confirm `mokutil --sb-state` says enabled and the system boots (Zorin/Ubuntu shim is signed; third-party modules such as NVIDIA/VirtualBox need MOK enrolment — check any out-of-tree modules first with `lsmod` / `dkms status`).
5. **Stage 2 — TPM2 + PIN**:
   `sudo ~/projects/tba-dotfiles/system/dracut/02-enroll-tpm-pin.sh`
   - Refuses to run unless Secure Boot is enabled.
   - Backs up crypttab to `/etc/crypttab.voor-tpm`, runs `systemd-cryptenroll --tpm2-device=auto --tpm2-pcrs=7 --tpm2-with-pin=yes /dev/nvme0n1p3`, adds `tpm2-device=auto` to the crypttab entry, rebuilds the initrd.
   - The passphrase keyslot **stays**; it is the fallback. Do not wipe it.
   - Reboot and test: it should ask for the **TPM PIN**. Also test once that the passphrase still works.
6. Re-copy the LUKS header to the Ventoy USB (new keyslot), update the checksum, tick the last plan item, and refresh the restic snapshot.

## 6. What replaces `luks-header.img`?

The header file is a **one-time restore point**, only useful if the LUKS header gets damaged. The ongoing protection is:

- the **passphrase keyslot** (stays forever, even after TPM+PIN),
- a **header copy on the Ventoy USB** (offline, refreshed after stage 2),
- optionally the same header in the **restic/Google Drive backup**. The header alone does not expose data without a passphrase, but an old header + an old leaked passphrase can still unlock the disk, so keep it encrypted in restic (it is) and **never** upload it unencrypted.

After stage 2, the old header copy no longer matches the keyslots. Replace it, then shred the old file with `sudo shred -u ~/luks-header.img` (run it yourself with `!` or say "shred it" explicitly).

## 7. Rescue paths

| Situation | Action |
|---|---|
| New kernel/initrd fails to boot | GRUB → Advanced → `6.8.0-149-generic` (initramfs-tools initrd) |
| Dracut initrd broken, both fail | Ventoy → Ubuntu rescue ISO → `cryptsetup open /dev/nvme0n1p3 nvme0n1p3_crypt`, mount, restore `/boot/initrd-backup-initramfs-tools/*` and `grub.cfg`, `update-initramfs -u -k all`, `update-grub` |
| LUKS header damaged | Rescue ISO → `cryptsetup luksHeaderRestore /dev/nvme0n1p3 --header-backup-file <USB>/TBA-OS-Backup-20261123/luks-header/zenbook-nvme0n1p3-luks-header-20261119.img` (passphrase from the time of the copy) |
| TPM refuses after a BIOS/Secure Boot change | Boot with the **passphrase** (always works), then re-enrol: `systemd-cryptenroll --wipe-slot=tpm2 /dev/nvme0n1p3` and run stage 2 again |
| Forgot the PIN | Passphrase, then `--wipe-slot=tpm2` and re-enrol |
| Back to initramfs-tools | `sudo apt install initramfs-tools cryptsetup-initramfs && sudo apt purge dracut-core dracut && sudo update-initramfs -u -k all && sudo update-grub`; restore `/etc/crypttab` from `/etc/crypttab.voor-tpm` if stage 2 ran |
| Data lost | `tba-backup restore` (restic password from your safe place; rclone remote `gdrive`) |

Always keep the **passphrase** and the **restic password** reachable outside this laptop.

## 8. Risk notes

- Stage 1 changes the early-boot stack. It is reversible (backups + fallback kernel + Ventoy), but only start it when you have time and the Ventoy stick is within reach.
- PCR 7 binds to the Secure Boot state and its certificates. A firmware update or key change can invalidate the TPM unlock; the passphrase is the way back.
- PCR 7 alone does not detect a swapped kernel/initrd when Secure Boot is not enforcing the initrd (unified kernel images would). This is a pragmatic laptop setup, not a hardened one.
- Unverified: Krita/OBS theme preselection, first signed commit, the live behaviour of `tba-backup.timer` (enabled, not yet seen firing).

## 9. Optional: Ventoy TBA build

The newer TBA build on the Ventoy stick (Zorin 18.1 Pro ISO, 2.0 V3 overlay/builder, live-detection and `~/.face` fixes) was only surveyed. Candidates to port into the repo later: the live-detection logic, the `~/.face` fix, parts of the overlay. Nothing has been imported; ask Claude to diff it against `~/projects/tba-dotfiles` when you want that.

## 10. Quick reference

```sh
# repo + plan
cd ~/projects/tba-dotfiles
$EDITOR home/tba-thema-plan.md

# backup
tba-backup run && tba-backup check && tba-backup list

# TPM / SB state
mokutil --sb-state
systemd-cryptenroll /dev/nvme0n1p3     # lists keyslots / tokens

# header copy (root)
sudo cryptsetup luksHeaderBackup /dev/nvme0n1p3 --header-backup-file /media/gebruiker/Ventoy/TBA-OS-Backup-<date>/luks-header/header.img
```
