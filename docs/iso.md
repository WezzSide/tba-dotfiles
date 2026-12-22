# TBA // OS ISO for team laptops

What you get: stock Zorin OS 18 + the five TBA packages, zram, firewall on, Void Black defaults
for every account, and the full user layer applied at each user's first login.

## Build

1. Build the packages: `packaging/build-assets.sh` and `packaging/build-deb.sh` (five `.deb` files in `dist/`).
2. Download the Zorin OS 18 ISO from zorin.com and check its SHA256. Use Core unless every target laptop
   has its own Pro licence.
3. `packaging/build-iso.sh /path/to/Zorin-OS-18.1-Core-64-bit.iso`
   It needs sudo, network and about 25 GB free, and takes about ten minutes. The ISO and its `.sha256`
   land in `~/.local/share/tba-iso/`. The boot records of the stock ISO are kept, so Secure Boot works as before.
4. Test it in a VM: `TBA_VM_DIR=~/.local/share/tba-vm/iso-test TBA_VM_ISO=<the iso> tools/vm-test/run --iso`.
   The last test is in `docs/evidence/20261203-iso-1.3.0-beta9/`.

An ISO for one specific machine: `packaging/build-iso.sh --profile <name>`, with the profiles in
`packaging/profiles/`. The first one is the ZBook, see [zbook-dual-boot.md](zbook-dual-boot.md).

## Install from a Ventoy stick

1. Copy the `.iso` onto the Ventoy partition and check it: `sha256sum` against the `.sha256` file.
2. Boot the laptop from the stick (HP: F9) and pick the ISO. With Secure Boot on, Ventoy asks once to enrol
   its own key; that is Ventoy's step, not the ISO's. If the normal mode does not start, use Ventoy's GRUB2 mode.
3. In the installer choose "Erase disk", then Advanced features: LVM with encryption. That wipes the disk.
4. After the first login the desktop finishes setting itself up in a few minutes; it needs network.

The same steps work in Cubic: in its chroot terminal drag `dist/*.deb` and `packaging/iso-chroot.sh` onto
the window and run `bash iso-chroot.sh`.

Not in the image on purpose: browser, Obsidian and LibreOffice tweaks (they live in per-user profiles
that do not exist yet), API keys and logins, Ollama models, the LUKS header backup (per machine).
