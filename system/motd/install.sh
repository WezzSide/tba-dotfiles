#!/usr/bin/env bash
# Install the TBA // OS login banner. Run: sudo system/motd/install.sh   (undo: sudo rm /etc/update-motd.d/05-tba)
set -euo pipefail
install -m 755 "$(dirname "${BASH_SOURCE[0]}")/05-tba" /etc/update-motd.d/05-tba
echo "installed /etc/update-motd.d/05-tba"
