#!/usr/bin/env bash
# Stage 1: replace initramfs-tools with dracut (systemd initrd) so LUKS can unlock via TPM2 + PIN later.
# Run as root, with a rescue stick at hand (Ventoy: ubuntu-24.04 ISO). Undo: see README.md.
# The 6.8.0-149 kernel keeps its initramfs-tools initrd untouched as a fallback (GRUB -> Advanced options).
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "run with sudo" >&2; exit 1; }
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
BK=/boot/initrd-backup-initramfs-tools
KVER=$(uname -r)
for f in "$BK/initrd.img-6.8.0-149-generic" "$BK/crypttab" "$REPO/dist/tba-zorin-boot_1.1.0-2_all.deb"; do
    [[ -s $f ]] || { echo "missing prerequisite: $f" >&2; exit 1; }
done
# one transaction: the repacked boot package keeps the TBA theme installed while initramfs-tools goes away
apt-get install -y "$REPO/dist/tba-zorin-boot_1.1.0-2_all.deb" dracut
install -d /etc/dracut.conf.d
cat > /etc/dracut.conf.d/90-tba-luks.conf <<'CONF'
hostonly="yes"
add_dracutmodules+=" systemd crypt lvm dm plymouth tpm2-tss "
CONF
dracut --force --kver "$KVER"            # only the running kernel; the 6.8 initrd stays as it is
lsinitrd "/boot/initrd-$KVER.img" 2>/dev/null | grep -qE 'cryptsetup|systemd-cryptsetup' || { echo "initrd lacks LUKS tooling; NOT touching GRUB" >&2; exit 1; }
lsinitrd "/boot/initrd-$KVER.img" 2>/dev/null | grep -q 'etc/crypttab' || { echo "initrd lacks crypttab" >&2; exit 1; }
update-grub
echo "OK. Reboot now: you should be asked for the disk passphrase as before."
echo "If boot fails: GRUB -> Advanced options -> 6.8.0-149-generic (old initrd), or boot the Ventoy Ubuntu ISO."
