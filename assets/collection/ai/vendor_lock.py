#!/usr/bin/env python3
"""Verify separately fetched amd64 release inputs and record their provenance."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

CLAUDE_FPR = "31DDDE24DDFAB679F42D7BD2BAA929FF1A7ECACE"


def digest(path):
    with path.open("rb") as stream:
        result = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
        return result.hexdigest()


def checked(path, sha, size=None):
    if (size is not None and path.stat().st_size != size) or digest(path) != sha:
        raise ValueError(f"Publisher checksum or size differs for {path.name}")
    return {"file": path.name, "sha256": sha, "bytes": path.stat().st_size}


def github(vendor, tool, package, file):
    metadata = json.loads((vendor / f"{tool}-release.json").read_text())
    if metadata["draft"] or metadata["prerelease"]:
        raise ValueError(f"{tool} release must be stable")
    asset = next(a for a in metadata["assets"] if a["name"] == package)
    algorithm, expected = asset["digest"].split(":")
    if algorithm != "sha256":
        raise ValueError("Expected a SHA-256 release asset digest")
    return {
        **checked(vendor / file, expected, asset["size"]), "version": metadata["tag_name"],
        "url": asset["browser_download_url"], "license": "Apache-2.0",
        "verification": "SHA-256 and size from the official GitHub release asset metadata via HTTPS",
    }


def claude(vendor):
    manifest = vendor / "claude-manifest.json"
    with tempfile.TemporaryDirectory() as home:
        command = ["gpg", "--batch", "--homedir", home]
        key = vendor / "claude-release-key.asc"
        listing = subprocess.check_output([*command, "--with-colons", "--show-keys", key], text=True)
        fingerprints = [line.split(":")[9] for line in listing.splitlines() if line.startswith("fpr:")]
        if fingerprints != [CLAUDE_FPR]:
            raise ValueError("Unexpected Claude Code signing key")
        keyring = Path(home) / "release.gpg"
        subprocess.run([*command, "--output", keyring, "--dearmor", key], check=True)
        subprocess.run(["gpgv", "--keyring", keyring, vendor / "claude-manifest.json.sig", manifest], check=True)
    content = json.loads(manifest.read_text())
    version = (vendor / "claude-stable.txt").read_text().strip()
    if content["version"] != version:
        raise ValueError("Claude Code release manifest version differs")
    artifact = content["platforms"]["linux-x64"]
    return {
        **checked(vendor / "claude-claude", artifact["checksum"], artifact["size"]),
        "version": version, "license": "Anthropic commercial software terms",
        "url": f"https://downloads.claude.ai/claude-code-releases/{version}/linux-x64/claude",
        "verification": f"Signed Anthropic manifest with fingerprint {CLAUDE_FPR}, then SHA-256 and size",
    }


def node(vendor):
    checksums = (line.split() for line in (vendor / "node-SHASUMS256.txt").read_text().splitlines())
    expected, filename = next((sha, name) for sha, name in checksums if name.endswith("-linux-x64.tar.xz"))
    version = filename.removeprefix("node-").removesuffix("-linux-x64.tar.xz")
    if not version.startswith("v22."):
        raise ValueError("Expected the selected Node 22 LTS branch")
    return {
        **checked(vendor / filename, expected), "version": version,
        "url": f"https://nodejs.org/dist/{version}/{filename}",
        "license": "MIT and bundled notices", "verification": "Publisher SHASUMS256.txt via HTTPS",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vendor", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    entries = {
        "codex": github(args.vendor, "codex", "codex-package-x86_64-unknown-linux-musl.tar.gz", "codex.tar.gz"),
        "claude": claude(args.vendor),
        "gemini": github(args.vendor, "gemini", "gemini-cli-bundle.zip", "gemini.zip"),
        "node": node(args.vendor),
    }
    entries["gemini"]["depends"] = ["node"]
    lock = {"built_for": "Zorin OS 17.3 Pro amd64", "verified_utc": datetime.now(timezone.utc).isoformat(),
            "package_version": "1.1.0-1", "artifacts": entries}
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(lock, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
