#!/bin/bash
# Runs inside the container started by test-install.sh: installs the five packages from /dist in three
# steps, checks defaults, alternatives and diversions, then removes everything and looks for leftovers.
set -u
export DEBIAN_FRONTEND=noninteractive
step() { echo; echo "=== $*"; }
D=/dist
step "base"; . /etc/os-release; echo "$PRETTY_NAME"
apt-get update -qq 2>&1 | tail -1
step "1 assets + defaults"
apt-get install -y -qq --no-install-recommends "$D"/tba-zorin-assets_*_all.deb "$D"/tba-zorin-defaults_*_all.deb >/tmp/i1.log 2>&1; echo "rc=$?"; tail -3 /tmp/i1.log
dpkg -l 'tba-*' | grep '^ii' | awk '{print $2, $3}'
for d in zorin GNOME; do printf 'XDG_CURRENT_DESKTOP=%s gtk-theme=' $d; XDG_CURRENT_DESKTOP=$d GSETTINGS_BACKEND=memory gsettings get org.gnome.desktop.interface gtk-theme; done
XDG_CURRENT_DESKTOP=zorin:GNOME GSETTINGS_BACKEND=memory gsettings get org.gnome.desktop.background picture-uri-dark
test -f "$(XDG_CURRENT_DESKTOP=zorin GSETTINGS_BACKEND=memory gsettings get org.gnome.desktop.background picture-uri | tr -d \' | sed 's|file://||')" && echo "default wallpaper file exists"
ls /usr/share/icons/TBA-Void-Black/cursors | wc -l; ls /usr/share/sounds/TBA/stereo | wc -l; ls /usr/share/icons/hicolor/scalable/apps/tba-zorin.svg
step "2 boot"
apt-get install -y -qq --no-install-recommends "$D"/tba-zorin-boot_*_all.deb >/tmp/i2.log 2>&1; echo "rc=$?"; grep -iE 'error|warn|fail' /tmp/i2.log | head -8
update-alternatives --display default.plymouth 2>&1 | sed -n 1,3p
update-alternatives --display gdm-theme.gresource 2>&1 | sed -n 1,3p
gresource list /usr/share/gnome-shell/theme/TBA-Void-Black/gnome-shell-theme.gresource | wc -l
dpkg-divert --list | grep tba
step "3 user layer + metapackage"
apt-get install -y -qq --no-install-recommends "$D"/tba-os-desktop_*_all.deb "$D"/tba-zorin-desktop_*_all.deb >/tmp/i3.log 2>&1; echo "rc=$?"; grep -iE 'error|warn|fail|not applied' /tmp/i3.log | head -8
dpkg -l 'tba-*' | grep -c '^ii'
update-alternatives --display default.plymouth 2>&1 | sed -n 1,3p
ls /usr/bin/tba-os-setup /etc/xdg/autostart/tba-os-setup.desktop; ls -d /boot/grub/tba-void-pulse /etc/default/grub.d/95-tba-pulse.cfg 2>&1
dpkg --audit; echo "audit rc=$?"
step "4 remove everything"
apt-get remove -y -qq tba-zorin-desktop tba-os-desktop tba-zorin-boot tba-zorin-defaults tba-zorin-assets >/tmp/r.log 2>&1; echo "rc=$?"; grep -iE 'error|warn|fail' /tmp/r.log | head -8
dpkg -l 'tba-*' 2>/dev/null | grep -E '^(ii|rc)' | awk '{print $1,$2}'
update-alternatives --display default.plymouth 2>&1 | sed -n 1,2p
dpkg-divert --list | grep -c tba
for p in /usr/share/themes/TBA-Void-Black /usr/share/icons/TBA-Void-Black /usr/share/tba-zorin /usr/share/tba-os /boot/grub/tba-zorin /boot/grub/tba-void-pulse /usr/share/glib-2.0/schemas/99_zzzz_tba-zorin.gschema.override; do [ -e "$p" ] && echo "LEFT: $p"; done
XDG_CURRENT_DESKTOP=zorin GSETTINGS_BACKEND=memory gsettings get org.gnome.desktop.interface gtk-theme
echo "=== done"
