#!/usr/bin/env python3
"""Check the background loaded by both GNOME Shell modes in a compiled theme."""
import argparse
from pathlib import Path, PurePosixPath
import re
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resource", type=Path)
    parser.add_argument("artwork", type=Path)
    args = parser.parse_args()
    expected = args.artwork.read_bytes()
    theme = PurePosixPath("/org/gnome/shell/theme")
    mismatches = []
    for name in ("gdm.css", "gnome-shell.css"):
        css = subprocess.check_output(["gresource", "extract", args.resource, theme / name]).decode()
        rules = re.findall(r"#lockDialogGroup\s*\{([^}]+)\}", css)
        images = re.findall(r"""url\(\s*["']?([^"'\s)]+)["']?\s*\)""", "\n".join(rules))
        if not images:
            mismatches.append(f"{name}: #lockDialogGroup has no image")
            continue
        image = images[-1].removeprefix("resource://")
        data = subprocess.check_output(["gresource", "extract", args.resource, theme / image])
        if data != expected:
            mismatches.append(f"{name}: #lockDialogGroup resolves to different artwork ({image})")
    if mismatches:
        parser.exit(1, "\n".join(mismatches) + "\n")
    print("PASS: gdm.css and gnome-shell.css resolve #lockDialogGroup to the requested artwork")


if __name__ == "__main__":
    main()
