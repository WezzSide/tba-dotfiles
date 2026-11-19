# TBA // OS ISO for team laptops (Cubic)

What you get: stock Zorin OS 18 + the three TBA packages, zram, firewall on, Void Black defaults
for every account, and the full user layer applied at each user's first login.

1. Build the packages: `packaging/build-deb.sh 1.2.0` → `dist/tba-os-desktop_1.2.0_all.deb`.
   The 1.1.0 artwork packages are in `dist/` too (rebuilt with `dpkg-repack` from this laptop).
2. Download the Zorin OS 18 ISO from zorin.com and check its SHA256.
3. Open **Cubic**, pick an empty project folder, select the ISO.
   Project page: set the volume name to `TBA_OS`, release name `TBA // OS`, version `1.2`.
4. In the chroot terminal: drag `dist/*.deb` and `packaging/iso-chroot.sh` onto the window,
   then run `bash iso-chroot.sh`.
5. Next pages: keep the newest kernel; leave the package list alone; choose `xz` compression.
6. Generate. The ISO and its checksum land in the project folder.
7. Test it in a VM first (GNOME Boxes), then write it with `dd` or Impression to a USB stick.

Not in the image on purpose: browser, Obsidian and LibreOffice tweaks (they live in per-user profiles
that do not exist yet), API keys and logins, Ollama models, the LUKS header backup (per machine).
