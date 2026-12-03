# ISO test of 1.3.0~beta9 (3 December 2026)

`packaging/build-iso.sh` turned the stock `Zorin-OS-18.1-Core-64-bit.iso`
(SHA-256 `44649b97bd307fc4c8529205d098ebbf98575a1e1ba2ee7d7005b697af1721d5`, not compared with zorin.com here)
into `TBA-OS-1.3.0-beta9-zorin18.1-amd64.iso` (4.1 GB,
SHA-256 `87f6a1ad80a57ac578233a66572f82301f2a72c27c27d8b0688116cff727e8c6`). `build.log` is the build without the download lines.

Tested in a new QEMU/KVM machine with UEFI Secure Boot on (`tools/vm-test/run --iso`, 1280×800, empty 40 GB disk).
The ISO was attached as a CD, not started through Ventoy.

| Check | Result | Evidence |
|---|---|---|
| Boots with Secure Boot on | The installer starts, in TBA colours | `01` |
| Install with "Erase disk", LVM and encryption; updates and third-party software unticked | Completes; the installer shows the TBA slide | `02`, `03` |
| First boot from disk | Pulse passphrase prompt | `04` |
| Type, Escape, type again | Nothing typed after Escape is shown | `05` |
| Unlock and login screen | TBA login screen | `06` |
| First login | Desktop with the TBA theme, icons and wallpaper about four minutes after login | `07` |

## Not covered

Booting the ISO from a Ventoy stick, real hardware, the "Try" session, an install with updates or third-party
drivers ticked (that asks for a Secure Boot key), an install beside another system, GRUB on the installed
system (it went by between screenshots), and what the first-login setup downloaded (the machine had no ssh).

## Known

- The image also holds `docker.io` and `cubic`: `tba-os-desktop` recommends them and the chroot script
  installs recommended packages.
- The login screen still shows the mark behind the user list and the Zorin logo (beta 8 finding 3).
