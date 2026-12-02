#!/usr/bin/env python3
"""Archive the desktop collection from its release manifest."""
import argparse
import hashlib
from pathlib import Path
import re
import zipfile


def checksum(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("desktop", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = args.desktop.resolve()
    prefix = "TBA-Zorin-Desktop-1.1.0/"
    candidates = {}
    for line in (source / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", maxsplit=1)
        relative = Path(name)
        if not re.fullmatch("[0-9a-f]{64}", expected) or relative.is_absolute() or ".." in relative.parts or name in candidates:
            raise ValueError(f"Invalid release manifest entry: {name}")
        if relative.parts[:2] == ("source", "reference-originals"):
            continue
        path = source / relative
        if not path.is_file() or path.resolve() != path or checksum(path) != expected:
            raise ValueError(f"Missing or changed release input: {name}")
        candidates[name] = expected
    manifest = "".join(f"{digest}  {name}\n" for name, digest in candidates.items())
    with zipfile.ZipFile(args.output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as release:
        for name in candidates:
            release.write(source / name, prefix + name)
        release.writestr(prefix + "SHA256SUMS", manifest)
    with zipfile.ZipFile(args.output) as release:
        if release.testzip() is not None:
            raise ValueError("Desktop release ZIP failed verification")


if __name__ == "__main__":
    main()
