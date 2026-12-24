#!/usr/bin/env bash
# Builds an installable TBA // OS ISO from a stock Zorin OS 18 ISO, without Cubic: unpacks the live
# filesystem, installs the five packages from dist/ in a chroot (packaging/iso-chroot.sh), repacks it and
# writes a new ISO that keeps the original boot records, so Secure Boot and Ventoy work as with the stock ISO.
# Needs sudo, network (the packages pull dependencies from the Zorin and Ubuntu archives), xorriso and
# squashfs-tools, and about 25 GB free.
#   packaging/build-iso.sh /path/to/Zorin-OS-18.1-Core-64-bit.iso
#   packaging/build-iso.sh --profile zbook-fury-15-g8 <iso>    adds the drivers and software for one machine
#   TBA_ISO_DIR=/somewhere    work and output folder (default ~/.local/share/tba-iso)
#   TBA_DEB_DIR=/somewhere    folder with the five packages (default dist/; release.sh puts them elsewhere)
# A profile is a folder in packaging/profiles/ with chroot.sh (runs in the image) and iso.sh (edits the ISO files).
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd -P)
PROFILE=
if [ "${1:-}" = --profile ]; then
    PROFILE=$REPO/packaging/profiles/${2:?--profile needs a name}; shift 2
    [ -x "$PROFILE/chroot.sh" ] || { echo "no such profile: $PROFILE" >&2; exit 1; }
fi
SRC=$(readlink -f "${1:?usage: build-iso.sh [--profile name] <stock Zorin OS 18 ISO>}")
VERSION=$(cat "$REPO/VERSION")
W=${TBA_ISO_DIR:-$HOME/.local/share/tba-iso}
DEBS=${TBA_DEB_DIR:-$REPO/dist}
# "Zorin OS 18.1 Core 64bit" on the stock ISO
info=$(mktemp -d); xorriso -osirrox on -indev "$SRC" -extract /.disk/info "$info/info" >/dev/null 2>&1 || true
BASE=$(head -1 "$info/info" 2>/dev/null || true); rm -rf "$info"
ZORIN=$(grep -oE '[0-9]+\.[0-9]+' <<< "$BASE" | head -1) || { echo "not a Zorin OS ISO: $SRC" >&2; exit 1; }
OUT=$W/TBA-OS-${VERSION//\~/-}${PROFILE:+-$(basename "$PROFILE")}-zorin$ZORIN-amd64.iso
X=$W/x; ROOT=$W/root
ls "$DEBS"/tba-{zorin-assets,zorin-boot,zorin-defaults,zorin-desktop,os-desktop}_"${VERSION}"_all.deb >/dev/null

step() { printf '\n=== %s\n' "$*"; }
unmount() { for m in dev/pts dev proc sys run; do sudo umount -lq "$ROOT/$m" 2>/dev/null || true; done; }
trap unmount EXIT

step "unpack $SRC"
unmount; sudo rm -rf "$X" "$ROOT"; mkdir -p "$X"
xorriso -osirrox on -indev "$SRC" -extract / "$X" >/dev/null 2>&1
chmod -R u+w "$X"
sudo unsquashfs -q -d "$ROOT" "$X/casper/filesystem.squashfs" >/dev/null

step "install the packages in the chroot"
for m in dev dev/pts proc sys run; do sudo mount --bind "/$m" "$ROOT/$m"; done
sudo mkdir -p "$ROOT/tmp/tba"
sudo cp "$DEBS"/tba-*_"${VERSION}"_all.deb "$REPO/packaging/iso-chroot.sh" "$ROOT/tmp/tba/"
[ -z "$PROFILE" ] || sudo cp -r "$PROFILE" "$ROOT/tmp/tba/profile"
# no services may start inside the chroot
printf '#!/bin/sh\nexit 101\n' | sudo tee "$ROOT/usr/sbin/policy-rc.d" >/dev/null; sudo chmod 755 "$ROOT/usr/sbin/policy-rc.d"
sudo chroot "$ROOT" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LANG=C.UTF-8 bash /tmp/tba/iso-chroot.sh
sudo chroot "$ROOT" dpkg-query -W --showformat='${Package} ${Version}\n' > "$X/casper/filesystem.manifest"
sudo chroot "$ROOT" dpkg -l 'tba-*' | awk '/^ii/{print $2, $3}'
extra=()
if [ -n "$PROFILE" ]; then
    # the profile can bring a newer kernel; the live system and the installer have to use that same one
    sudo cp "$ROOT"/boot/vmlinuz-* "$X/casper/vmlinuz"        # chroot.sh leaves exactly one
    sudo cp "$ROOT"/boot/initrd.img-* "$X/casper/initrd.zstd"
    sudo chown "$(id -u):$(id -g)" "$X/casper/vmlinuz" "$X/casper/initrd.zstd"
    chmod 644 "$X/casper/vmlinuz" "$X/casper/initrd.zstd"
    "$PROFILE/iso.sh" "$X"
    for f in casper/vmlinuz casper/initrd.zstd boot/grub/grub.cfg boot/grub/loopback.cfg; do extra+=(-map "$X/$f" "/$f"); done
fi
sudo rm -rf "$ROOT/usr/sbin/policy-rc.d" "$ROOT/tmp/tba" "$ROOT"/var/lib/apt/lists/*_Packages
unmount

step "repack the live filesystem"
sudo du -sx --block-size=1 "$ROOT" | cut -f1 > "$X/casper/filesystem.size"
rm -f "$X/casper/filesystem.squashfs" "$X/casper/filesystem.squashfs.gpg"
sudo mksquashfs "$ROOT" "$X/casper/filesystem.squashfs" -comp zstd -Xcompression-level 19 -b 131072 -noappend -quiet -no-progress
sudo chown "$(id -u):$(id -g)" "$X/casper/filesystem.squashfs"
printf 'TBA // OS %s (%s)' "$VERSION" "$BASE" > "$X/.disk/info"
# same file list as the stock md5sum.txt, minus the signature that no longer matches
(cd "$X" && awk '{print $2}' md5sum.txt | grep -v 'filesystem.squashfs.gpg' | xargs md5sum > md5sum.new && mv md5sum.new md5sum.txt)

step "write $OUT"
rm -f "$OUT"
xorriso -indev "$SRC" -outdev "$OUT" -boot_image any replay -volid "TBA_OS_ZORIN_${ZORIN//./_}" \
    -rm /casper/filesystem.squashfs.gpg -- \
    -map "$X/casper/filesystem.squashfs" /casper/filesystem.squashfs \
    -map "$X/casper/filesystem.manifest" /casper/filesystem.manifest \
    -map "$X/casper/filesystem.size" /casper/filesystem.size \
    -map "$X/.disk/info" /.disk/info \
    "${extra[@]}" \
    -map "$X/md5sum.txt" /md5sum.txt 2>&1 | grep -vE '^xorriso : UPDATE' | tail -8
(cd "$W" && sha256sum "$(basename "$OUT")" > "$(basename "$OUT").sha256")
sudo rm -rf "$ROOT" "$X"
ls -la "$OUT" "$OUT.sha256"
