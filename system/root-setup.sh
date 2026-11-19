#!/usr/bin/env bash
# TBA // OS system layer: apt tools, Espanso (Wayland), Cubic, kitty as default terminal, GRUB theme.
# Run as root: pkexec ~/tba-dotfiles/system/root-setup.sh [espanso.deb]
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
export DEBIAN_FRONTEND=noninteractive

echo "› apt: kitty direnv gh"
apt-get update -qq
apt-get install -y -qq kitty direnv gh software-properties-common >/dev/null

if [[ -n ${1:-} && -r $1 ]]; then
    echo "› espanso (Wayland build)"
    apt-get install -y -qq "$1" >/dev/null
    setcap "cap_dac_override+p" "$(command -v espanso)"   # Wayland: espanso reads keyboard events via /dev/input
fi

echo "› cubic (custom ISO builder, official PPA)"
add-apt-repository -y ppa:cubic-wizard/release >/dev/null
apt-get install -y -qq cubic >/dev/null

echo "› kitty as the default terminal"
update-alternatives --set x-terminal-emulator /usr/bin/kitty >/dev/null

echo "› GRUB theme TBA Void Pulse"
"$HERE/grub/install-theme.sh" 2>&1 | tail -2
echo "✔ system layer done"
