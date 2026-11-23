# LUKS unlock with TPM2 + PIN (dracut)

State before: initramfs-tools + cryptsetup-initramfs, root LUKS2 on /dev/nvme0n1p3, Secure Boot off.
Backups made 2026-11-23: LUKS header, crypttab, fstab, grub, both initrds in /boot/initrd-backup-initramfs-tools/
and on the Ventoy stick (TBA-OS-Backup-20261123/luks-header/).

1. `sudo system/dracut/01-switch-to-dracut.sh`, reboot, confirm the normal passphrase prompt and desktop.
2. Enable Secure Boot in the BIOS, boot, confirm `mokutil --sb-state`.
3. `sudo system/dracut/02-enroll-tpm-pin.sh`, reboot, confirm the PIN prompt.

Rescue: GRUB -> Advanced -> 6.8.0-149-generic (initramfs-tools initrd), or Ventoy Ubuntu ISO.
Header restore (last resort): `cryptsetup luksHeaderRestore /dev/nvme0n1p3 --header-backup-file <img>`.
Undo stage 1: `apt install initramfs-tools cryptsetup-initramfs && update-initramfs -u -k all`
(tba-zorin-boot 1.1.0-2 accepts either initramfs tool).
