#!/usr/bin/env bash
# Builds tba-os-desktop_<version>_all.deb from this repo into dist/.
# The package carries the TBA // OS user layer + Pulse boot splash + GRUB theme and applies the
# user layer to every account at its next login (once; `tba-os-setup` re-runs it by hand).
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd)
VERSION=${1:-$(cat "$REPO/VERSION")}
MAINTAINER=${TBA_MAINTAINER:-THE BLACK AGENCY <wesley@bolk.dev>}
B=$(mktemp -d); trap 'rm -rf "$B"' EXIT
P=$B/tba-os-desktop

mkdir -p "$P/DEBIAN" "$P/usr/share/tba-os" "$P/usr/bin" "$P/etc/xdg/autostart" "$P/usr/share/plymouth/themes"
# assets/ is the source of the tba-zorin packages, design/ and preview/ are artwork in progress, and docs/
# holds this machine's plans and handoffs. None of it is user layer. The packages are public, so the theme plan and
# system/dracut stay out too: they say where this machine's backups and LUKS header are kept.
rsync -a --exclude .git --exclude .github --exclude dist --exclude packaging --exclude assets --exclude design --exclude preview \
    --exclude /home/tba-thema-plan.md --exclude /system/dracut \
    --include docs/iso.md --exclude 'docs/*' "$REPO/" "$P/usr/share/tba-os/dotfiles/"
# TBA // Cipher runs from here (tba theme cipher): one shared copy, not one in every home directory
rsync -aR "$REPO"/assets/cipher/./{install-user.sh,install-icons.sh,generated/themes,generated/wallpapers,generated/icons,generated/terminal} \
    "$REPO"/assets/cipher/./libreoffice/{install.sh,TBA-Cipher.oxt,templates} "$P/usr/share/tba-os/cipher/"
# the Chakra Petch weights the theme asks for; install-user.sh copies them to the user's font folder
install -D -m 644 -t "$P/usr/share/tba-os/cipher/fonts/chakra-petch" "$REPO"/assets/fonts/chakra-petch/{ChakraPetch-*.ttf,OFL.txt}
cp -a "$REPO/system/plymouth/tba-void-pulse" "$P/usr/share/plymouth/themes/"
# console echo off before the passphrase prompt, back on for the rescue shell (see the script)
for d in init-top panic; do
    install -D -m 755 "$REPO/system/initramfs/tba-console-echo" "$P/usr/share/initramfs-tools/scripts/$d/tba-console-echo"
done

cat > "$P/usr/bin/tba-os-setup" <<'SH'
#!/bin/sh
# Applies the TBA // OS user layer to the current account. --first-login runs it only once.
# --refresh replaces an older ~/tba-dotfiles with the packaged one after an upgrade. The old copy is kept next
# to it, and a git checkout is never touched.
marker="${XDG_STATE_HOME:-$HOME/.local/state}/tba/os-setup.done"
[ "${1:-}" = --first-login ] && [ -e "$marker" ] && exit 0
# not in the live session of an installer ISO: it would download tools into RAM before the install
[ "${1:-}" = --first-login ] && [ -d /cdrom/casper ] && exit 0
if [ "${1:-}" = --refresh ] && [ -e "$HOME/tba-dotfiles" ]; then
    if [ -L "$HOME/tba-dotfiles" ] || [ -e "$HOME/tba-dotfiles/.git" ]; then
        echo "~/tba-dotfiles is your own checkout; update it with git instead" >&2; exit 1
    fi
    old="$HOME/tba-dotfiles.voor-$(cat /usr/share/tba-os/dotfiles/VERSION)-$(date +%Y%m%d-%H%M%S)"
    mv "$HOME/tba-dotfiles" "$old" && echo "previous copy kept in $old"
fi
# links point into a per-user copy, so the user can still edit and commit their own dotfiles
[ -d "$HOME/tba-dotfiles" ] || cp -a /usr/share/tba-os/dotfiles "$HOME/tba-dotfiles"
"$HOME/tba-dotfiles/install.sh" && mkdir -p "$(dirname "$marker")" && touch "$marker"
SH
chmod 755 "$P/usr/bin/tba-os-setup"

cat > "$P/etc/xdg/autostart/tba-os-setup.desktop" <<'DT'
[Desktop Entry]
Type=Application
Name=TBA // OS first-login setup
Exec=/usr/bin/tba-os-setup --first-login
OnlyShowIn=GNOME;zorin:GNOME;
NoDisplay=true
X-GNOME-Autostart-Delay=5
DT

cat > "$P/DEBIAN/control" <<CTL
Package: tba-os-desktop
Version: $VERSION
Section: x11
Priority: optional
Architecture: all
Maintainer: $MAINTAINER
Depends: tba-zorin-assets (>= 1.1.0), tba-zorin-boot (>= 1.1.0), plymouth, grub-common, python3-pil, chafa, eza, bat, fzf, zoxide, fd-find, btop, git-delta, kitty, direnv, git, gh, rsync, curl, unzip, libnotify-bin, gir1.2-gtop-2.0
Recommends: docker.io | docker-ce, cubic
Description: TBA // OS desktop layer (Void Black)
 User layer (shell, banner, tool themes, kitty, Starship, atuin, lazygit, yazi, mise,
 presentation mode, day-cycle wallpaper, weekly update check), the optional Cipher
 look, app presets, the animated Pulse
 boot splash and the Pulse GRUB theme. Every account gets the user layer at its next login.
CTL

cat > "$P/DEBIAN/postinst" <<'PI'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
    T=/usr/share/plymouth/themes/tba-void-pulse/tba-void-pulse.plymouth
    update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth "$T" 150
    update-alternatives --set default.plymouth "$T"
    /usr/share/tba-os/dotfiles/system/grub/install-theme.sh >/dev/null 2>&1 || echo "tba-os-desktop: GRUB theme not applied" >&2
    # every kernel, not only the newest: an older image that has the Pulse splash without the console-echo
    # script would still show the passphrase after Escape
    update-initramfs -u -k all >/dev/null 2>&1 || echo "tba-os-desktop: initramfs not rebuilt for every kernel; run: sudo update-initramfs -u -k all" >&2
fi
PI
cat > "$P/DEBIAN/prerm" <<'PR'
#!/bin/sh
set -e
if [ "$1" = remove ]; then
    update-alternatives --remove default.plymouth /usr/share/plymouth/themes/tba-void-pulse/tba-void-pulse.plymouth || true
    rm -f /etc/default/grub.d/95-tba-pulse.cfg
fi
PR
cat > "$P/DEBIAN/postrm" <<'PO'
#!/bin/sh
set -e
if [ "$1" = remove ] || [ "$1" = purge ]; then
    rm -rf /boot/grub/tba-void-pulse
    command -v update-grub >/dev/null && update-grub >/dev/null 2>&1 || true
    update-initramfs -u -k all >/dev/null 2>&1 || true
fi
PO
chmod 755 "$P/DEBIAN/postinst" "$P/DEBIAN/prerm" "$P/DEBIAN/postrm"

mkdir -p "$REPO/dist"
dpkg-deb --root-owner-group -Zxz --build "$P" "$REPO/dist/tba-os-desktop_${VERSION}_all.deb" >/dev/null
echo "$REPO/dist/tba-os-desktop_${VERSION}_all.deb"
