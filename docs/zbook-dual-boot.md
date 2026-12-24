# TBA // OS on the ZBook Fury 15 G8, next to Windows

One ISO for one machine: `packaging/profiles/zbook-fury-15-g8/`. The hardware was read on the ZBook itself
(CyberCommandCenter) on 21 and 22 December 2026.

## What the image adds

| Part | In the image | Why |
| --- | --- | --- |
| NVIDIA T1200 | driver 595 with modules built and signed by Canonical | the branch Zorin installs itself; no compiling at kernel updates, works with Secure Boot on or off |
| Intel UHD (i7-11800H) | `intel-media-va-driver-non-free` | drives the screen, decodes video; the T1200 is used on demand |
| Wi-Fi, Bluetooth, sound, Ethernet | newest Ubuntu HWE kernel and firmware | the drivers are in the kernel (`iwlwifi`, SOF, `e1000e`) |
| Thunderbolt, BIOS, fingerprint, sensors | `bolt`, `fwupd`, `fprintd`, `thermald` | libfprint knows the Synaptics FS7605 reader (06cb:00f0) |
| SOC host | Docker with Compose, KVM with virt-manager | Wazuh and lab machines; `vm.max_map_count` is already high enough in Ubuntu 24.04 |
| Management | Tailscale, OpenSSH reachable over the tailnet only | for tba-beheertool |
| Laptop as server | lid closed on the charger keeps running | the containers stay up |

Wazuh itself is not in the image: it is rolled out with tba-beheertool. Google Chrome, Office tools and the like
come from `tba preset`.

## Where it is installed

On DATA2 (E:), the Samsung 980 PRO, chosen by Wes on 22 December 2026. The whole disk is emptied first, because none of
the four disks is empty and E: can shrink by 2.4 GiB only. Installing on part of a Windows disk is not supported by
this image.

The Ubuntu installer has an old bug (Launchpad 1396379): it puts the boot loader on the first EFI partition it finds,
which here is the one of Windows. The installer icon therefore starts `tba-target-disk` first. It refuses internal
disks with Windows partitions, so DATA2 only becomes a choice once it is empty, and it detaches every other disk until
the next reboot.

## Emptying DATA2

Windows still uses this disk, so a backup alone is not enough. Measured on the ZBook on 21 and 22 December:

| On E: | Size | What has to happen |
| --- | ---: | --- |
| `OneDrive` | 232 GiB | Desktop, Documents, Downloads, Pictures, Music and Videos of Windows point here. OneDrive itself syncs to C:, so do not assume this folder is in the cloud |
| `Apps\Docker` | 120 GiB | data of Docker Desktop (`WslDataFolder`); clean up with `docker system prune` first, then move it in Docker Desktop's settings |
| `Users`, `Desktop` | 41 GiB | old profile data, with 155 files or folders the first scan could not read |
| `WpSystem` | 2 GiB | 10,009 files encrypted with EFS; readable only with the certificates of this Windows account |
| Ollama models | in the above | the variable `OLLAMA_MODELS` points to E: |

F: has 322 GiB free: enough for everything except Docker. C: has 154 and D: 142 GiB free.

- [ ] A full backup in Google Drive (`gdrive-bolky187`, restic), with the repository password stored outside the ZBook.
- [ ] A restore test of that backup in a new folder, compared with the source. The open points are in
      `DATA2-backupcontrole.csv` in the ZBook project folder.
- [ ] The EFS certificates exported with their private key.
- [ ] `OneDrive`, `Users`, `Desktop` copied to F:, and each Windows folder moved with Properties > Location.
- [ ] Docker and `OLLAMA_MODELS` moved.
- [ ] Windows restarted and used for a few days with E: offline (Disk Management > right-click the disk > Offline).
      Anything that still needs E: shows up now, while it can be undone with one click.
- [ ] The disk also holds HP Sure Recover (`SR_AED`, `SR_IMAGE`) and a recovery partition. They disappear too, so make a
      Windows recovery stick first. The recovery environment Windows itself uses is on the C: disk and stays.
- [ ] Wes says that the disk may be erased. **This cannot be undone.**

Then, in Disk Management, bring the disk online and delete the volumes. Windows does not let you delete the EFI and
recovery partitions there. For those: `diskpart`, `list disk`, `select disk <n>`, `detail disk`. Go on only if it says
Samsung SSD 980 PRO, then `clean`. The number can differ from the one in the inventory.

## Build (on the ProBook)

```sh
sudo apt install inkscape python3-fonttools xorriso squashfs-tools
git clone -b claude/project-thread-luswe4 https://github.com/WezzSide/tba-dotfiles ~/tba-iso-build
cd ~/tba-iso-build
export GLIB_COMPILE_RESOURCES=$HOME/.cache/tba/glib-dev-bin/usr/bin/glib-compile-resources
packaging/build-assets.sh && packaging/build-deb.sh
packaging/build-iso.sh --profile zbook-fury-15-g8 ~/.local/share/tba-vm/zorin181/Zorin-OS-18.1-Core-64-bit.iso
```

The 18.1 ISO is fine: the build replaces its kernel with the newest one. The result and its `.sha256` are in
`~/.local/share/tba-iso/`. Then test it in the VM before it goes on a stick, see [iso.md](iso.md).

## Before you install

- [ ] The BitLocker recovery keys of C: and F: are somewhere outside the ZBook. On 21 December C: was encrypted with
      its protection off and D: was decrypting.
- [ ] Windows is shut down completely: `shutdown /s /t 0`, not sleep or hibernate.
- [ ] DATA2 is empty, see above.
- [ ] Leave Secure Boot, TPM and the storage settings in the BIOS as they are. The image does not need a change, and a
      change can make BitLocker ask for the recovery key.

## Install

1. Start the ZBook from the stick: F9 at power-on, then "TBA // OS for ZBook Fury 15 G8". It must end in the live
   desktop. If the installer opens by itself, stop: that is not this image.
2. In the live desktop, open a terminal: `sudo tba-zbook-check`. Every line should say `ok`. If Wi-Fi, a graphics card
   or sound says `MISS`, stop here; nothing has been changed.
3. Open the installer icon (it is called "Install RELEASE") and pick the Samsung 980 PRO. The window must say that only that disk is left.
4. In the installer, untick **Download updates** and **Install third-party software**. The NVIDIA driver is already
   in the image, and with the box ticked the installer asks for a Secure Boot key password, which this image does not
   need. Then: **Erase disk and install**, then **Advanced features > LVM with encryption**. It must show only the
   Samsung 980 PRO. If it shows another disk or mentions Windows, stop.
5. Restart and remove the stick.

## After the first start

1. `sudo update-grub`: the Windows disks are back, so the menu now gets a Windows entry.
2. The installer puts Zorin OS first in the firmware's boot order. To keep Windows as the default: `efibootmgr`
   shows the entries; put Windows Boot Manager first with
   `sudo efibootmgr -o <windows>,<ubuntu>`. Choose TBA // OS with F9.
3. `sudo timedatectl set-local-rtc 1`, or both systems keep changing each other's clock.
4. `sudo tba-zbook-check`, then `sudo tailscale up`.
5. `sudo usermod -aG docker,libvirt "$USER"` and log in again. Membership of `docker` equals root rights.
6. Start Windows once and check that it comes up without asking for a recovery key.

## Undo

Start Windows and format the disk as an empty data disk. What stays behind is one boot entry in the firmware
(`bcdedit /enum firmware`, or delete it in the BIOS boot menu). The old contents only come back from the backup.

## Tested

On 22 December 2026 in a virtual machine on the ProBook, with Secure Boot on, a stand-in Windows disk and an empty
target disk: the image starts the live desktop from both boot menus, the guard refuses the Windows disk and detaches
it, the install with LVM and encryption ends on the target disk, the installed system starts, and the Windows disk is
bit for bit the same afterwards.

Not tested: a start from the Ventoy stick, the drivers on the real ZBook, and every step on the ZBook itself.
