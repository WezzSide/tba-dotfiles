#!/usr/bin/env bash
# Runs on the build machine with the unpacked ISO folder as argument (called by packaging/build-iso.sh).
# The menu starts the live desktop, not the installer: the disk guard has to run first.
set -euo pipefail
cfg=$1/boot/grub/grub.cfg
sed -i -E 's/ maybe-ubiquity / /; s/"Try or Install Zorin OS/"TBA \/\/ OS for ZBook Fury 15 G8/' "$cfg"
# the driver is in the image, so the separate NVIDIA entry has nothing left to do
awk '/^menuentry .*modern NVIDIA drivers/ {skip=1} !skip {print} skip && /^}/ {skip=0}' "$cfg" > "$cfg.new"
mv "$cfg.new" "$cfg"
if grep -qE 'maybe-ubiquity|nvidia-zorin' "$cfg"; then echo "iso.sh: the boot menu still starts the installer" >&2; exit 1; fi
