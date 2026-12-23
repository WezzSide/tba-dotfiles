#!/usr/bin/env bash
# Builds tba-defend-desktop (1.4): the blue-team tool set by NIST CSF 2.0 function plus the TBA // Defend menu
# and the tba-defend command, into dist/. Architecture all and no system probing, so it builds anywhere
# with dpkg-deb. Package names are checked against Ubuntu 24.04 (noble), the Zorin 18 base.
#   packaging/build-defend.sh [version]     version defaults to the VERSION file
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd -P)
VER=${1:-$(cat "$REPO/VERSION")}
MAINT=${TBA_MAINTAINER:-THE BLACK AGENCY <wesley@bolk.dev>}
B=$(mktemp -d); trap 'rm -rf "$B"' EXIT
R=$B/tba-defend-desktop
python3 "$REPO/defend/menu/build_menu.py" >/dev/null

install -d "$R/DEBIAN" "$R/usr/bin" "$R/usr/share/applications" "$R/usr/share/desktop-directories" \
    "$R/etc/xdg/menus/applications-merged" "$R/usr/share/doc/tba-defend-desktop"
install -m 0755 "$REPO/defend/bin/tba-defend" "$R/usr/bin/tba-defend"
install -m 0755 "$REPO/defend/menu/bin/tba-defend-run" "$R/usr/bin/tba-defend-run"
install -m 0644 "$REPO"/defend/menu/applications/*.desktop "$R/usr/share/applications/"
install -m 0644 "$REPO"/defend/menu/desktop-directories/*.directory "$R/usr/share/desktop-directories/"
install -m 0644 "$REPO/defend/menu/menus/tba-defend.menu" "$R/etc/xdg/menus/applications-merged/"
install -m 0644 "$REPO/defend/README.md" "$R/usr/share/doc/tba-defend-desktop/README.md"
echo "/etc/xdg/menus/applications-merged/tba-defend.menu" >"$R/DEBIAN/conffiles"

# Depends: light tools that do nothing until used. Recommends: services that start on install (IDS, fail2ban,
# clamav updates). Suggests: tools that can lock you out or need a decision first (usbguard blocks new USB
# devices from the moment it starts). volatility3 and sigma-cli are not in noble: `tba-defend extras` (pipx).
cat >"$R/DEBIAN/control" <<CTL
Package: tba-defend-desktop
Version: $VER
Section: admin
Priority: optional
Architecture: all
Maintainer: $MAINT
Depends: nmap, arp-scan, lynis, openscap-scanner, ssg-debderived, ufw, gufw, apparmor-utils, clamav, yara,
 rkhunter, wireshark, tshark, timeshift, restic, testdisk, pipx, kitty
Recommends: zenmap, fail2ban, suricata, suricata-update, clamav-daemon
Suggests: usbguard, chkrootkit, tba-zorin-desktop
Description: TBA // Defend: blue-team tools for TBA // OS workstations
 The workstation half of TBA // OS 1.4 "Purple": identification, hardening,
 detection, response and recovery tools from the Ubuntu archive, grouped in a
 TBA // Defend menu by the six NIST CSF 2.0 functions (Govern, Identify,
 Protect, Detect, Respond, Recover), and the tba-defend command
 (tba-defend status shows all six at a glance). The SOC stack (Wazuh) runs on
 a separate machine.
CTL
cat >"$R/DEBIAN/postinst" <<'PI'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
    command -v update-desktop-database >/dev/null && update-desktop-database -q /usr/share/applications || true
    # The firewall is NOT switched on here: on fleet machines it would block the tailnet services
    # (sshd, Beszel agent, Zorin Connect). tba-defend status flags it; enable it with gufw or tba-beheertool.
fi
exit 0
PI
chmod 0755 "$R/DEBIAN/postinst"
mkdir -p "$REPO/dist"
dpkg-deb --root-owner-group -Zxz --build "$R" "$REPO/dist/tba-defend-desktop_${VER}_all.deb" >/dev/null
echo "$REPO/dist/tba-defend-desktop_${VER}_all.deb"
