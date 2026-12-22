#!/usr/bin/env python3
"""Generate the boot and login package against the running image chroot."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

VERSION = os.environ.get('TBA_VERSION', '1.1.0-1')
MAINTAINER = os.environ.get('TBA_MAINTAINER', 'THE BLACK AGENCY <tba@localhost>')
PLY = "usr/share/plymouth/themes/tba-void"
GDM = "usr/share/gnome-shell/theme/TBA-Void-Black/gnome-shell-theme.gresource"
GRUB_THEME_DIR = "boot/grub/tba-zorin"
SLIDE = "usr/share/ubiquity-slideshow/slides/welcome.html"
GDM_DCONF = "etc/dconf/db/gdm.d/95-tba-login"

THEME = """[Plymouth Theme]
Name=TBA Void Black
Description=TBA // OS boot theme using Plymouth's two-step renderer
ModuleName=two-step

[two-step]
Font=Ubuntu 14
TitleFont=Ubuntu Bold 24
ImageDir=/usr/share/plymouth/themes/tba-void
DialogHorizontalAlignment=.5
DialogVerticalAlignment=.5
HorizontalAlignment=.5
VerticalAlignment=.65
WatermarkHorizontalAlignment=.5
WatermarkVerticalAlignment=.38
Transition=none
TransitionDuration=0.0
BackgroundStartColor=0x{canvas}
BackgroundEndColor=0x{canvas}
ProgressBarBackgroundColor=0x454545
ProgressBarForegroundColor=0x{accent}
MessageBelowAnimation=true

[boot-up]
UseFirmwareBackground=false
UseEndAnimation=false
UseProgressBar=true

[shutdown]
UseFirmwareBackground=false
UseEndAnimation=false

[reboot]
UseFirmwareBackground=false
UseEndAnimation=false

[updates]
UseProgressBar=true
ProgressBarShowPercentComplete=true
Title=Installing Updates...
SubTitle=Do not turn off your computer

[system-upgrade]
UseProgressBar=true
ProgressBarShowPercentComplete=true
Title=Upgrading System...
SubTitle=Do not turn off your computer

[firmware-upgrade]
UseProgressBar=true
ProgressBarShowPercentComplete=true
Title=Upgrading Firmware...
SubTitle=Do not turn off your computer
"""


def write(root, relative, content, mode=0o644):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    path.chmod(mode)
    return path


def gdm_resource(root, work, artwork):
    # Extract aliases from the current package resource so login retains all
    # upstream styles, widgets and assets. Install the result independently.
    source = Path("/usr/share/themes/ZorinBlue-Dark/gnome-shell/gnome-shell-theme.gresource")
    names = subprocess.check_output(["gresource", "list", source], text=True).splitlines()
    tree = ET.Element("gresources")
    resource = ET.SubElement(tree, "gresource", {"prefix": "/"})
    export = work / "gresource"
    export.mkdir()
    # Both upstream CSS variants use this alias. Replace it in the new
    # resource so GDM and the shell lock screen keep their native styles.
    login_image = "/org/gnome/shell/theme/assets/login-background.png"
    if login_image not in names:
        raise ValueError("The Zorin shell theme is missing the login background")
    for name in names:
        relative = Path(name.lstrip("/"))
        if not name.startswith("/") or ".." in relative.parts:
            raise ValueError(f"Invalid GResource path: {name}")
        path = export / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if name == login_image:
            shutil.copyfile(artwork, path)
        else:
            path.write_bytes(subprocess.check_output(["gresource", "extract", source, name]))
        ET.SubElement(resource, "file").text = relative.as_posix()
    manifest = work / "theme.xml"
    ET.ElementTree(tree).write(manifest, encoding="utf-8", xml_declaration=True)
    output = root / GDM
    output.parent.mkdir(parents=True)
    # The kit ships a pinned compiler for image builds; on a host use the installed one.
    bundled = Path(__file__).parent / "tools/glib-compile-resources"
    compiler = str(bundled) if bundled.is_file() else os.environ.get("GLIB_COMPILE_RESOURCES") or shutil.which("glib-compile-resources")
    if not compiler:
        raise ValueError("glib-compile-resources not found (package libglib2.0-dev-bin)")
    subprocess.run([compiler, "--sourcedir", export, "--target", output, manifest], check=True)


def main(output):
    # TBA_ASSETS_ROOT is the collection's desktop/ folder; without it the installed assets package is read.
    source = os.environ.get("TBA_ASSETS_ROOT")
    base = Path(source) if source else Path("/usr/share/tba-zorin")
    wallpapers = Path(source) / "wallpapers" if source else Path("/usr/share/backgrounds/tba")
    assets = base / "boot/void-black"
    token = json.loads((base / "branding/design-tokens.json").read_text())["profiles"]["void-black"]
    color = token["canvas"]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        root = work / "package"
        theme = root / PLY
        theme.mkdir(parents=True)
        # Use the distro's accessible input widgets, keyboard indicators and
        # native two-step callbacks instead of implementing a password reader.
        spinner = Path("/usr/share/plymouth/themes/spinner")
        for entry in spinner.glob("*.png"):
            if entry.name != "watermark.png":
                shutil.copyfile(entry, theme / entry.name)
        for required in ("entry.png", "bullet.png", "lock.png"):
            if not (theme / required).is_file():
                raise ValueError(f"The target spinner theme is missing {required}")
        shutil.copyfile(assets / "boot-wordmark.png", theme / "watermark.png")
        write(root, f"{PLY}/tba-void.plymouth", THEME.format(canvas=color[1:], accent=token["accent"][1:]))
        # GRUB treats a leading hash as a comment. Use its decimal RGB format.
        rgb = ",".join(str(int(color[start:start + 2], 16)) for start in (1, 3, 5))
        fragment = write(root, f"{PLY}/tba-void.grub", f"if background_color {rgb}; then\n  clear\nfi\n")
        subprocess.run(["grub-script-check", fragment], check=True)
        # The graphical menu is rendered before Linux unlocks the root volume.
        # Keep both the theme and its font on the filesystem containing /boot.
        grub_theme = root / GRUB_THEME_DIR
        shutil.copytree("/usr/share/grub/themes/zorin", grub_theme)
        shutil.copyfile("/usr/share/grub/unicode.pf2", grub_theme / "unicode.pf2")
        if not (grub_theme / "theme.txt").is_file():
            raise ValueError("The target GRUB theme has no descriptor")
        write(root, "etc/default/grub.d/90-tba-visibility.cfg", f"""GRUB_TIMEOUT_STYLE=menu
GRUB_TIMEOUT=5
GRUB_THEME=/{GRUB_THEME_DIR}/theme.txt
GRUB_FONT=/{GRUB_THEME_DIR}/unicode.pf2
""")
        # The login variant has no shield behind GDM's centred user list (tools/login-background, VM finding 3)
        login = wallpapers / "void-black-login-4k.png"
        gdm_resource(root, work, login if login.is_file() else wallpapers / "void-black-vector-4k.png")
        # Hide the distribution logo under the user list. The gdm dconf profile reads system-db:gdm before the
        # greeter defaults, so this key wins over the one Zorin ships. dconf update runs in postinst and postrm.
        write(root, GDM_DCONF, "# TBA // OS: no distribution logo on the login screen (tba-zorin-boot)\n"
              "[org/gnome/login-screen]\nlogo=''\n")
        write(root, SLIDE, """<div class="header"><h1 class="slidetitle">TBA // OS</h1></div>
<div class="main wide"><img class="background" alt="" src="screenshots/tba-void.png" /></div>
""")
        shutil.copyfile(assets / "splash-1920.png", root / Path(SLIDE).parent / "tba-slide.png")
        screenshot = root / Path(SLIDE).parent / "screenshots"
        screenshot.mkdir()
        (root / Path(SLIDE).parent / "tba-slide.png").rename(screenshot / "tba-void.png")
        notices = root / "usr/share/doc/tba-zorin-boot"
        notices.mkdir(parents=True)
        for package in ("plymouth-theme-spinner", "grub-common", "grub-theme-zorin"):
            shutil.copyfile(f"/usr/share/doc/{package}/copyright", notices / f"{package}-copyright")
        write(root, "DEBIAN/control", f"""Package: tba-zorin-boot
Version: {VERSION}
Architecture: all
Maintainer: {MAINTAINER}
Depends: tba-zorin-assets (= {VERSION}), plymouth, plymouth-theme-spinner, gdm3, initramfs-tools | linux-initramfs-tool, grub-common
Section: admin
Priority: optional
Description: TBA Void Black Plymouth, login and installer presentation
 Registers independent boot and GDM theme alternatives and a slideshow slide.
""")
        write(root, "DEBIAN/preinst", f"""#!/bin/sh
set -eu
case "$1" in
 install|upgrade) dpkg-divert --package tba-zorin-boot --rename --add /{SLIDE} ;;
esac
""", 0o755)
        write(root, "DEBIAN/postinst", f"""#!/bin/sh
set -eu
if [ "$1" = configure ]; then
    update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth /{PLY}/tba-void.plymouth 240 --slave /usr/share/plymouth/themes/default.grub default.plymouth.grub /{PLY}/tba-void.grub
    update-alternatives --install /usr/share/gnome-shell/gdm-theme.gresource gdm-theme.gresource /{GDM} 30
    if command -v dconf >/dev/null; then dconf update; fi
    if test -e /boot/grub/grub.cfg; then update-grub; fi
    dpkg-trigger --no-await update-initramfs
fi
""", 0o755)
        write(root, "DEBIAN/postrm", f"""#!/bin/sh
set -eu
case "$1" in
 remove|abort-install|disappear)
    update-alternatives --remove default.plymouth /{PLY}/tba-void.plymouth
    update-alternatives --remove gdm-theme.gresource /{GDM}
    if command -v dconf >/dev/null; then dconf update; fi
    dpkg-divert --package tba-zorin-boot --rename --remove /{SLIDE}
    if test -e /boot/grub/grub.cfg; then update-grub; fi
    if command -v update-initramfs >/dev/null; then dpkg-trigger --no-await update-initramfs; fi
    ;;
esac
""", 0o755)
        subprocess.run(["dpkg-deb", "--root-owner-group", "-Zxz", "--build", root, output], check=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
