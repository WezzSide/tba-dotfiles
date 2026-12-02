#!/usr/bin/env python3
"""Generate the payload list using only the isolated desktop release tree."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTORIES = ("boot", "branding", "docs", "icons", "scripts", "sounds",
               "source", "terminal", "tests", "themes", "wallpapers")
ROOT_FILES = ("README.md", "START-HERE.html", "asset-catalog.json",
              "install.sh", "profiles.json", "uninstall.sh")
DESKTOP_DIRS = {"icons", "sounds", "themes", "terminal", "wallpapers"}


def files():
    yield from (ROOT / name for name in ROOT_FILES)
    for directory in DIRECTORIES:
        for path in (ROOT / directory).rglob("*"):
            name = path.relative_to(ROOT)
            if any(part.startswith(".") and part != ".libadwaita" for part in name.parts):
                continue
            if "__pycache__" in name.parts or path.name == "ATLAS-DOC-RECEIPT.md":
                continue
            if path.is_symlink():
                raise ValueError(f"Unexpected release symlink: {name}")
            if path.is_file():
                yield path


def digest(path):
    with path.open("rb") as stream:
        value = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
        return value.hexdigest()


def main():
    paths = sorted(files())
    payload = ROOT / "desktop-payload.json"
    names = [path.relative_to(ROOT).as_posix() for path in paths
             if path.relative_to(ROOT).parts[0] in DESKTOP_DIRS
             or path.relative_to(ROOT).as_posix() in {
                 "README.md", "START-HERE.html", "profiles.json", "install.sh",
                 "uninstall.sh", "scripts/tba_desktop.py",
             }]
    payload.write_text(json.dumps({"files": names}, indent=2) + "\n")
    (ROOT / "SHA256SUMS").write_text("".join(
        f"{digest(path)}  {path.relative_to(ROOT).as_posix()}\n" for path in sorted([*paths, payload])
    ))


if __name__ == "__main__":
    main()
