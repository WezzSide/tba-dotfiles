#!/usr/bin/env bash
# Runs INSIDE Cubic's chroot terminal (step "Customize"). Turns a stock Zorin OS 18 ISO into TBA // OS.
# Before running: copy dist/*.deb and this script into the chroot (drag them onto Cubic's terminal,
# they land in the current directory), then: bash iso-chroot.sh
set -euo pipefail
cd "$(dirname "$0")"
export DEBIAN_FRONTEND=noninteractive

apt-get update
apt-get install -y ./tba-zorin-assets_*.deb ./tba-zorin-boot_*.deb ./tba-os-desktop_*.deb
apt-get install -y systemd-zram-generator ufw
ufw --force enable >/dev/null 2>&1 || sed -i 's/^ENABLED=no/ENABLED=yes/' /etc/ufw/ufw.conf

# new accounts start dark and in TBA colours even before the first-login setup has run
mkdir -p /etc/dconf/db/local.d /etc/dconf/profile
[ -e /etc/dconf/profile/user ] || printf 'user-db:user\nsystem-db:local\n' > /etc/dconf/profile/user
grep -v '^#' /usr/share/tba-os/dotfiles/dconf/desktop.ini > /etc/dconf/db/local.d/10-tba-os
dconf update

apt-get clean
rm -f ./*.deb
echo "✔ TBA // OS layer is in the image. Continue in Cubic (kernel → compression → generate)."
