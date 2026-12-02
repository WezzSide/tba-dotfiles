#!/usr/bin/env python3
"""Bundle verified support files for the personal Void Black candidate."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
DESKTOP = "20261118-TBA-Zorin-Desktop-1.1.0.zip"
KIT = "20261118-TBA-Zorin-ISO-Integration-1.1.0.zip"
DOCS = ("BUILD-1.1.0.md", "AI-TOOLS.md", "USB-AND-RECOVERY.md", "AUDIT-STATUS.md", "RECONCILIATION.md")


def checksum(path):
    with path.open("rb") as stream:
        result = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
        return result.hexdigest()


def collect(args):
    run = args.candidate
    files = {
        "START-HERE.md": run / "START-HERE.md",
        "BUILD-TEST-STATUS.md": run / "BUILD-TEST-STATUS.md",
        "release-lock.json": run / "release-lock.json",
        "packages/" + DESKTOP: run / DESKTOP,
        "packages/" + KIT: args.kit,
        "preview/START-HERE.html": ROOT / "desktop/START-HERE.html",
        "source/integration/owner_build_iso.py": ROOT / "integration/owner_build_iso.py",
        "source/integration/resume_after_assembly_error.py": ROOT / "integration/resume_after_assembly_error.py",
        "source/integration/owner-build-1.1.0.patch": args.patch,
    }
    for doc in DOCS:
        files["guides/" + doc] = ROOT / "docs" / doc
    selected = subprocess.check_output(["git", "ls-files", "-z", "--", "ai", "integration/tools", "integration/tests"], cwd=ROOT)
    for name in filter(None, selected.decode().split("\0")):
        files["source/" + name] = ROOT / name
    for package in args.package:
        files["packages/" + package.name] = package
    if args.optional:
        files["optional/" + args.optional.name] = args.optional
    for entry in args.evidence:
        files["evidence/" + entry.name] = entry
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--kit", type=Path, required=True)
    parser.add_argument("--patch", type=Path, required=True)
    parser.add_argument("--package", type=Path, action="append", default=[])
    parser.add_argument("--optional", type=Path)
    parser.add_argument("--evidence", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    files = collect(args)
    for name, path in files.items():
        if not path.is_file() or path.is_symlink() or path.suffix.lower() in {".iso", ".qcow2"}:
            raise ValueError(f"Unexpected support input: {name}")
    manifest = "".join(f"{checksum(path)}  {name}\n" for name, path in sorted(files.items()))
    with zipfile.ZipFile(args.output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=3) as archive:
        for name, path in sorted(files.items()):
            archive.write(path, name)
        archive.writestr("SHA256SUMS", manifest)
    with zipfile.ZipFile(args.output) as archive:
        if archive.testzip() is not None or set(archive.namelist()) != set(files) | {"SHA256SUMS"}:
            raise ValueError("Support ZIP failed verification")


if __name__ == "__main__":
    main()
