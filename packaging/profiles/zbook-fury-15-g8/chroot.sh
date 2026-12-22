#!/usr/bin/env bash
# Runs inside the ISO chroot, after the TBA packages (called by packaging/iso-chroot.sh).
# Leaves exactly one kernel, the newest, with signed NVIDIA modules that match it.
set -euo pipefail
cd "$(dirname "$0")"
export DEBIAN_FRONTEND=noninteractive
die() { echo "zbook profile: $*" >&2; exit 1; }

install -d -m 755 /usr/share/keyrings
curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/noble.noarmor.gpg -o /usr/share/keyrings/tailscale-archive-keyring.gpg
echo 'deb [signed-by=/usr/share/keyrings/tailscale-archive-keyring.gpg] https://pkgs.tailscale.com/stable/ubuntu noble main' \
    > /etc/apt/sources.list.d/tailscale.list
apt-get update

# Zorin's own live NVIDIA scripts would install the same driver a second time
if dpkg -s nvidia-zorin-live >/dev/null 2>&1; then apt-get purge -y nvidia-zorin-live; fi
mapfile -t packages < <(grep -vE '^[[:space:]]*(#|$)' packages.txt)
apt-get install -y "${packages[@]}"

# one kernel only: the installer copies the kernel of the live system
kernel=$(dpkg-query -W -f '${Depends}' linux-image-generic-hwe-24.04 | grep -oE '[0-9]+\.[0-9]+\.[0-9]+-[0-9]+-generic' | head -1)
[ -n "$kernel" ] || die "cannot tell which kernel linux-image-generic-hwe-24.04 brings"
# live images leave the kernel file out of the file system
[ -e "/boot/vmlinuz-$kernel" ] || apt-get install -y --reinstall "linux-image-$kernel"
old=$(dpkg-query -W -f '${Package} ${db:Status-Abbrev}\n' 'linux-image-[0-9]*' 'linux-modules-[0-9]*' 'linux-modules-extra-[0-9]*' \
    'linux-headers-[0-9]*' 'linux-hwe-*-headers-*' 2>/dev/null | awk '$2 == "ii" {print $1}' | grep -vF "${kernel%-generic}" || true)
# shellcheck disable=SC2086  # a list of package names
[ -z "$old" ] || apt-get purge -y $old

cp -a rootfs/. /
chown -R root:root /usr/local/sbin/tba-target-disk /usr/local/sbin/tba-zbook-check /usr/local/bin/tba-install /etc/default/grub.d /etc/systemd/logind.conf.d
# ssh only over the tailnet; everything else stays closed (ufw is switched on in iso-chroot.sh)
ufw allow in on tailscale0 to any port 22 proto tcp >/dev/null

# the installer icon goes through the disk guard
desktop=/usr/share/applications/ubiquity.desktop
[ -f "$desktop" ] || die "$desktop is missing, the installer cannot be guarded"
command -v gnome-terminal >/dev/null || die "gnome-terminal is missing, the disk guard has no window to run in"
sed -i -E 's|^Exec=.*|Exec=gnome-terminal -- /usr/local/bin/tba-install|' "$desktop"

[ "$(ls /boot/vmlinuz-* | wc -l)" = 1 ] || die "more than one kernel left: $(ls /boot/vmlinuz-*)"
module=$(modinfo -k "$kernel" -F filename nvidia) || die "no NVIDIA module for kernel $kernel"
case $module in *dkms*) die "$module was compiled here; expected the signed one from Canonical" ;; esac
modinfo -k "$kernel" -F signer nvidia | grep -q Canonical || die "$module has no Canonical signature"
grep -q 'tailscale0' /etc/ufw/user.rules || die "the ssh firewall rule was not saved"
# package scripts also make one for the kernel of the build machine
find /boot -maxdepth 1 -name 'initrd.img-*' ! -name "initrd.img-$kernel" -delete
update-initramfs -u -k "$kernel"
echo "✔ ZBook profile: kernel $kernel, NVIDIA $(modinfo -k "$kernel" -F version nvidia)"
