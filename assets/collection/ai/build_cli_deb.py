#!/usr/bin/env python3
"""Build the system CLI bundle from the verified offline input lock."""
import argparse
import json
from pathlib import Path
import shutil
import stat
import subprocess
import tarfile
import tempfile
import zipfile

from vendor_lock import checked


def write(root, relative, text, mode=0o644):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(mode)


def plain_archive(archive, folder):
    """Extract only directories and regular files, without archive permissions."""
    for entry in archive:
        relative = Path(entry.name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe tar path: {entry.name}")
        destination = folder / relative
        if entry.isdir():
            destination.mkdir(parents=True, exist_ok=True)
            continue
        if not entry.isfile():
            raise ValueError(f"Unexpected nonregular tar entry: {entry.name}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with archive.extractfile(entry) as input_file, destination.open("xb") as output:
            shutil.copyfileobj(input_file, output)
        destination.chmod(0o755 if entry.mode & 0o111 else 0o644)


def zip_bundle(archive, folder):
    for entry in archive.infolist():
        relative = Path(entry.filename)
        mode = (entry.external_attr >> 16) & 0o170000
        if relative.is_absolute() or ".." in relative.parts or mode not in (0, stat.S_IFDIR, stat.S_IFREG):
            raise ValueError(f"Unexpected ZIP entry: {entry.filename}")
        if entry.is_dir():
            (folder / relative).mkdir(parents=True, exist_ok=True)
            continue
        target = folder / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with archive.open(entry) as source, target.open("xb") as destination:
            shutil.copyfileobj(source, destination)


def build(lock_path, vendor, output):
    lock = json.loads(lock_path.read_text())
    version = lock["package_version"]
    if version != "1.1.0-1":
        raise ValueError("Unexpected CLI bundle package version")
    files = {}
    for name in ("codex", "claude", "gemini", "node"):
        artifact = lock["artifacts"][name]
        name_on_disk = artifact["file"]
        if Path(name_on_disk).name != name_on_disk:
            raise ValueError("Invalid vendor file path")
        files[name] = vendor / name_on_disk
        checked(files[name], artifact["sha256"], artifact["bytes"])

    with tempfile.TemporaryDirectory() as staging:
        root = Path(staging)
        opt = root / "opt/tba-ai"
        opt.mkdir(parents=True)
        with tarfile.open(files["codex"], "r:gz") as archive:
            plain_archive(archive, opt / "codex")
        shutil.copyfile(files["claude"], opt / "claude")
        (opt / "claude").chmod(0o755)
        with zipfile.ZipFile(files["gemini"]) as archive:
            zip_bundle(archive, opt / "gemini")
        # GitHub publishes the bundle as ES modules without a package manifest.
        gemini_version = lock["artifacts"]["gemini"]["version"].removeprefix("v")
        write(opt, "gemini/package.json", json.dumps({
            "name": "@google/gemini-cli", "type": "module", "version": gemini_version,
        }) + "\n")
        node_prefix = f"node-{lock['artifacts']['node']['version']}-linux-x64/"
        with tarfile.open(files["node"], "r:xz") as archive:
            for member in (f"{node_prefix}bin/node", f"{node_prefix}LICENSE"):
                data = archive.getmember(member)
                destination = opt / "node" / member.removeprefix(node_prefix)
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(data) as source, destination.open("xb") as target:
                    shutil.copyfileobj(source, target)
                destination.chmod(0o755 if destination.name == "node" else 0o644)
        launchers = {
            "codex": 'exec /opt/tba-ai/codex/bin/codex -c check_for_update_on_startup=false "$@"',
            "claude": 'export DISABLE_AUTOUPDATER=1\nexec /opt/tba-ai/claude "$@"',
            "gemini": ('PATH=/opt/tba-ai/node/bin:$PATH\nexport PATH\n'
                       'exec /opt/tba-ai/node/bin/node /opt/tba-ai/gemini/gemini.js "$@"'),
        }
        for name, command in launchers.items():
            write(root, f"usr/bin/{name}", f"#!/bin/sh\n{command}\n", 0o755)
        write(root, "etc/gemini-cli/settings.json", '{"general":{"enableAutoUpdate":false}}\n')
        write(root, "usr/share/doc/tba-ai-cli/vendor-lock.json", lock_path.read_text())
        write(root, "DEBIAN/control", f"""Package: tba-ai-cli
Version: {version}
Architecture: amd64
Maintainer: THE BLACK AGENCY <tba@localhost>
Section: devel
Priority: optional
Depends: libc6 (>= 2.34), libstdc++6, ca-certificates
Description: System Codex CLI, Claude Code, and Gemini CLI for TBA
 Private offline tool payloads. Sign-in and service access are handled
 by each command. Update this copy by replacing the Debian package.
""")
        write(root, "DEBIAN/conffiles", "/etc/gemini-cli/settings.json\n")
        for directory in [root, *(path for path in root.rglob("*") if path.is_dir())]:
            directory.chmod(0o755)
        if output.exists():
            raise ValueError("Choose a new package output")
        subprocess.run(["dpkg-deb", "--root-owner-group", "-Zxz", "-z3", "--build", root, output], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lock", type=Path)
    parser.add_argument("vendor", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.lock, args.vendor, args.output)


if __name__ == "__main__":
    main()
