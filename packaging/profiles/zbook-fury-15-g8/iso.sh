#!/usr/bin/env bash
# Runs on the build machine with the unpacked ISO folder as argument (called by packaging/build-iso.sh).
# The menu starts the live desktop, not the installer: the disk guard has to run first.
# Both menus are edited: grub.cfg (normal start) and loopback.cfg (started from an ISO file, as Ventoy's
# GRUB2 mode does).
set -euo pipefail
for cfg in "$1/boot/grub/grub.cfg" "$1/boot/grub/loopback.cfg"; do
    [ -f "$cfg" ] || { echo "iso.sh: $cfg is missing" >&2; exit 1; }
    # boot=casper: chroot.sh rebuilds the initrd, and that one no longer starts the live system by itself
    # (the stock initrd has conf/conf.d/default-boot-to-casper.conf, which is not in the file system)
    sed -i -E 's/ maybe-ubiquity / boot=casper /; s/"Try or Install Zorin OS/"TBA \/\/ OS for ZBook Fury 15 G8/' "$cfg"
    # the driver is in the image, so the separate NVIDIA entry has nothing left to do
    awk '/^menuentry .*modern NVIDIA drivers/ {skip=1} !skip {print} skip && /^}/ {skip=0}' "$cfg" > "$cfg.new"
    mv "$cfg.new" "$cfg"
    if grep -qE 'maybe-ubiquity|nvidia-zorin' "$cfg"; then echo "iso.sh: $cfg still starts the installer" >&2; exit 1; fi
    if grep -E '^[[:space:]]*linux[[:space:]]' "$cfg" | grep -qv ' boot=casper '; then
        echo "iso.sh: a kernel line in $cfg has no boot=casper; the live system would not start" >&2; exit 1
    fi
done
