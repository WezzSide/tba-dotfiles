#!/usr/bin/env bash
# Installs the TBA Void Pulse GRUB theme into /boot/grub/tba-void-pulse and points GRUB at it
# via /etc/default/grub.d/95-tba-pulse.cfg (overrides 90-tba-visibility.cfg from tba-zorin-boot).
# Run as root. Undo: rm /etc/default/grub.d/95-tba-pulse.cfg && update-grub
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
DST=/boot/grub/tba-void-pulse
FONTS=/usr/share/fonts/truetype/jetbrains-mono-zorin-os
res=$(head -1 /sys/class/drm/card*-eDP-*/modes 2>/dev/null || echo 1920x1080)

rm -rf "$DST.new"
python3 "$HERE/build-theme.py" "$DST.new" "$res" >/dev/null
grub-mkfont -s 14 -o "$DST.new/jbm-regular-14.pf2" "$FONTS/JetBrainsMono-Regular.ttf" 2>/dev/null
grub-mkfont -s 16 -o "$DST.new/jbm-regular-16.pf2" "$FONTS/JetBrainsMono-Regular.ttf" 2>/dev/null
grub-mkfont -s 16 -o "$DST.new/jbm-bold-16.pf2" "$FONTS/JetBrainsMono-Bold.ttf" 2>/dev/null
rm -rf "$DST"; mv "$DST.new" "$DST"

cat > /etc/default/grub.d/95-tba-pulse.cfg <<CFG
# TBA // OS Void Pulse GRUB theme (tba-dotfiles/system/grub). Remove this file + update-grub to undo.
GRUB_THEME=$DST/theme.txt
GRUB_GFXMODE=$res,auto
CFG
update-grub
