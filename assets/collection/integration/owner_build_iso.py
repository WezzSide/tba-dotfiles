#!/usr/bin/env python3
"""Build a personal TBA Zorin 17.3 Pro ISO in a new local work directory.

Default/--preflight is read-only. --build must be run locally by the owner as
root. This script never writes a USB, installs host packages, accesses the
network, changes firmware, or overwrites a previous build. Failed work is kept.
The result is BUILT_AWAITING_BOOT_TESTS, not an installation-tested release.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import signal
import stat
import struct
import subprocess
import sys
import tempfile
import time
import uuid
import zipfile

PROJECT = Path("/home/gebruiker/Downloads/ISO's/Zorin OS (TBA)")
ISO_NAME = "Zorin-OS-17.3-Pro-64-bit.iso"
ISO_SHA256 = "de7b8ffe409fca8d3f473b853709f522d42fc45e68d1fd933453bbd72db86396"
ISO_BYTES = 7741827072
KIT_NAME = "20261118-TBA-Zorin-ISO-Integration-1.1.0.zip"
KIT_ROOT = "TBA-Zorin-ISO-Integration-1.1.0"
PACKAGE_VERSION = "1.1.0-1"
OFFLINE_PACKAGES = {
    "tba-zorin-assets": "all",
    "tba-ai-cli": "amd64",
    "tba-ai-tools": "all",
}
PACKAGES = (*OFFLINE_PACKAGES, "tba-zorin-defaults", "tba-zorin-boot")
LIVE_CHANGES = {"casper/initrd.zstd", "boot/grub/grub.cfg", "isolinux/menuentries.cfg", "isolinux/isolinux.cfg"}
ENV = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LANG": "C.UTF-8",
       "LC_ALL": "C.UTF-8", "TZ": "UTC"}
TOOLS = ("xorriso", "unsquashfs", "mksquashfs", "chroot", "unshare", "du", "cpio", "zstd")
MIN_FREE = 100 * 1024**3


class BuildError(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise BuildError(message)


def digest(path, algorithm="sha256"):
    h = hashlib.new(algorithm)
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024**2), b""):
            h.update(block)
    return h.hexdigest()


def no_symlink_path(path):
    path = Path(path).absolute()
    require(not any(p.is_symlink() for p in (path, *path.parents)),
            f"Symlink paths are not accepted for build inputs/outputs: {path}")
    return path


def image_path(root, name):
    path = root / name
    require(path.resolve().is_relative_to(root.resolve()),
            f"Image path escapes its extracted root: {name}")
    return path


def write(path, content, mode=0o644):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    path.chmod(mode)


def write_json(path, value):
    write(path, json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def checksum_entries(text, algorithm):
    """Parse the plain GNU checksum format; reject ambiguous/unsafe names."""
    width = {"md5": 32, "sha256": 64}[algorithm]
    result = []
    names = set()
    for line in text.splitlines():
        if not line:
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{" + str(width) + r"}) ([ *])(.+)", line)
        require(match is not None, "Unsupported checksum line/escaped filename")
        expected, marker, original = match.groups()
        name = original[2:] if original.startswith("./") else original
        p = PurePosixPath(name)
        require(not p.is_absolute() and ".." not in p.parts and name not in names
                and "\\" not in name and name not in ("", "."),
                f"Unsafe or duplicate checksum path: {original}")
        names.add(name)
        result.append((expected.lower(), marker, original, name))
    require(result, "Empty checksum manifest")
    return result


def verify_manifest(root, filename, algorithm):
    entries = checksum_entries((root / filename).read_text(), algorithm)
    for expected, _, _, name in entries:
        candidate = image_path(root, name)
        require(candidate.is_file(), f"Missing checksummed file: {name}")
        require(digest(candidate, algorithm) == expected, f"Checksum mismatch: {name}")
    return len(entries)


def kit_entries(archive):
    entries = archive.infolist()
    seen = set()
    for entry in entries:
        p = PurePosixPath(entry.filename)
        require(not p.is_absolute() and ".." not in p.parts and p.parts
                and p.parts[0] == KIT_ROOT and entry.filename not in seen
                and "\\" not in entry.filename,
                f"Unsafe or duplicate kit entry: {entry.filename}")
        mode = entry.external_attr >> 16
        require(not stat.S_ISLNK(mode), f"Symlink in kit: {entry.filename}")
        require(entry.is_dir() or stat.S_IFMT(mode) in (0, stat.S_IFREG),
                f"Special file in kit: {entry.filename}")
        seen.add(entry.filename)
    return entries


def read_only_command(command):
    p = subprocess.run(command, env=ENV, text=True, capture_output=True, check=False)
    require(p.returncode == 0,
            f"Read-only command failed ({p.returncode}): {command}\n{p.stderr[-3000:]}")
    return p.stdout + p.stderr


def preflight(args, min_free=MIN_FREE):
    require(sys.version_info >= (3, 10), "Python 3.10 or newer is required")
    require(os.uname().machine == "x86_64", "This builder requires an x86_64 Linux host")
    project = no_symlink_path(args.project)
    iso = no_symlink_path(args.iso or project / "iso" / ISO_NAME)
    kit = no_symlink_path(args.kit_zip or project / "integration-kit" / KIT_NAME)
    work_base = no_symlink_path(project / "build")
    require(project.is_dir(), f"Missing project directory: {project}")
    require(iso.is_file() and iso.stat().st_size == ISO_BYTES, "Unexpected source ISO size/path")
    require(kit.is_file(), f"Missing integration kit: {kit}")
    tools = {name: shutil.which(name, path=ENV["PATH"]) for name in TOOLS}
    require(all(tools.values()), f"Missing build tools: {[k for k,v in tools.items() if not v]}")
    print("Checking original ISO SHA-256 (read-only)...", flush=True)
    require(digest(iso) == ISO_SHA256, "The original ISO does not match the verified official image")
    lock = json.loads(no_symlink_path(args.release_lock).read_text())
    require(lock["kit"] == KIT_NAME and lock["version"] == PACKAGE_VERSION,
            "Integration kit name or package versions differ from the 1.1.0 release")
    package_files = {f"packages/{name}_{PACKAGE_VERSION}_{arch}.deb" for name, arch in OFFLINE_PACKAGES.items()}
    require(set(lock["packages"]) == package_files, "Release lock must enumerate every offline package")
    require(digest(kit) == lock["kit_sha256"], "Integration kit SHA-256 differs from the release lock")
    with zipfile.ZipFile(kit) as archive:
        entries = kit_entries(archive)
        require(archive.testzip() is None, "Kit ZIP integrity check failed")
        manifest = archive.read(KIT_ROOT + "/SHA256SUMS").decode("utf-8")
        manifest_entries = {name: expected for expected, _, _, name in checksum_entries(manifest, "sha256")}
        packaged_names = {entry.filename.removeprefix(KIT_ROOT + "/") for entry in entries if not entry.is_dir()}
        require(packaged_names == set(manifest_entries) | {"SHA256SUMS"}, "Kit manifest is incomplete")
        require(all(manifest_entries.get(name) == expected for name, expected in lock["packages"].items()),
                "Kit package hashes differ from the external release lock")
        require({name for name in manifest_entries if name.endswith(".deb")} == package_files,
                "Kit includes an unexpected package")
        for name, expected in manifest_entries.items():
            with archive.open(KIT_ROOT + "/" + name) as stream:
                h = hashlib.sha256()
                for block in iter(lambda: stream.read(8 * 1024**2), b""):
                    h.update(block)
            require(h.hexdigest() == expected, f"Kit internal checksum mismatch: {name}")
    disk = shutil.disk_usage(project)
    require(disk.free >= min_free, f"At least {min_free // 1024**3} GiB free is required for retained build/verification trees")
    help_text = subprocess.run([tools["unsquashfs"], "-help"], text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=ENV).stdout
    help_text = help_text.replace("[", "").replace("]", "")
    require("strict-errors" in help_text and "data-queue" in help_text and "frag-queue" in help_text,
            "Unsquashfs must support strict-errors and bounded cache memory")
    report = {
        "mode": "READ_ONLY_PREFLIGHT", "source_iso": str(iso), "source_sha256": ISO_SHA256,
        "source_bytes": ISO_BYTES, "kit_zip": str(kit), "kit_sha256": lock["kit_sha256"],
        "kit_entries": len(entries), "project": str(project), "work_base": str(work_base),
        "free_bytes": disk.free, "tools": tools, "profile": args.profile,
        "uid": os.geteuid(), "root_required_for_build": True,
        "network": "Build chroot commands run in a new network namespace",
        "usb_writes": False, "host_package_changes": False,
        "output_status": "A completed build will still require live and installed boot tests",
    }
    return report


class Runner:
    def __init__(self, work, tools):
        self.work, self.tools = work, tools
        self.log = (work / "build.log").open("x", encoding="utf-8")

    def run(self, command, label, capture=False):
        print(label, flush=True)
        self.log.write("\nCOMMAND " + json.dumps([str(x) for x in command]) + "\n")
        self.log.flush()
        output = []
        process = subprocess.Popen([str(x) for x in command], stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   text=True, encoding="utf-8", errors="replace", env=ENV,
                                   cwd=self.work, start_new_session=True)
        try:
            for line in process.stdout:
                self.log.write(line)
                if capture:
                    output.append(line)
            code = process.wait()
        except BaseException:
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                except ProcessLookupError:
                    pass
            self.log.write("INTERRUPTED: child process group stopped before cleanup\n")
            self.log.flush()
            raise
        self.log.write(f"EXIT {code}\n")
        self.log.flush()
        require(code == 0, f"{label} failed (exit {code}). See {self.work / 'build.log'}")
        return "".join(output)

    def native(self, root, command, label, extra_env=()):
        # Network isolation applies to every image-native package/tool command.
        return self.run([self.tools["unshare"], "--net", "--", self.tools["chroot"], root,
                         "/usr/bin/env", "-i", "PATH=" + ENV["PATH"], "LANG=C.UTF-8",
                         "LC_ALL=C.UTF-8", "TZ=UTC", "DEBIAN_FRONTEND=noninteractive",
                         *extra_env, *command], label, capture=True)


def squashfs_options(path):
    # The verified source is SquashFS v4, zstd, with no compressor-option block.
    with path.open("rb") as f:
        header = f.read(96)
    require(len(header) == 96, "Incomplete SquashFS header")
    magic, inodes, _, block_size, fragments = struct.unpack_from("<5I", header)
    compression, _, flags, ids, major, minor = struct.unpack_from("<6H", header, 20)
    require(magic == 0x73717368 and (major, minor) == (4, 0), "Unexpected SquashFS format")
    require(compression == 6 and block_size == 131072 and flags == 0x00C0,
            f"Unexpected source compression/flags: compressor={compression}, block={block_size}, flags={flags:#x}")
    # 0xC0 = duplicate detection + NFS exports; compression options absent.
    # zstd's documented default is 15. Do not silently guess custom options.
    return {"compressor": "zstd", "compression_level": 15, "block_size": block_size,
            "flags": flags, "inodes": inodes, "fragments": fragments, "ids": ids,
            "args": ["-comp", "zstd", "-Xcompression-level", "15", "-b", str(block_size),
                     "-exports", "-no-tailends"]}


def boot_signature(report):
    images, paths, options = [], [], []
    system = catalog = None
    for line in report.splitlines():
        if line.startswith("El Torito boot img"):
            fields = line.split(":", 1)[1].split()
            require(len(fields) == 8, "Unrecognized El Torito boot report")
            images.append(fields[:-1])  # LBA changes when the image is rebuilt.
        elif line.startswith("El Torito img path"):
            paths.append(line.split(":", 1)[1].strip())
        elif line.startswith("El Torito img opts"):
            options.append(line.split(":", 1)[1].strip())
        elif line.startswith("El Torito cat path"):
            catalog = line.split(":", 1)[1].strip()
        elif line.startswith("System area summary"):
            system = line.split(":", 1)[1].strip()
    require(len(images) == 2 and {x[1] for x in images} == {"BIOS", "UEFI"},
            "Expected both BIOS and UEFI boot images")
    require(system and "MBR" in system and "GPT" in system, "Missing hybrid MBR/GPT boot metadata")
    return {"images": images, "paths": paths, "options": options, "catalog": catalog, "system": system}


def compare_boot_files(original, rebuilt):
    checked = []
    candidates = []
    for directory in ("boot", "efi", "isolinux"):
        candidates.extend(p for p in (original / directory).rglob("*") if p.is_file())
    candidates.extend(original / "casper" / name for name in ("vmlinuz", "initrd.zstd"))
    for p in candidates:
        name = p.relative_to(original).as_posix()
        q = image_path(rebuilt, name)
        require(q.is_file(), f"Protected boot file missing: {name}")
        if name == "isolinux/boot.cat" or name in LIVE_CHANGES:
            continue  # The catalog encodes relocated boot-image sectors.
        if name == "isolinux/isolinux.bin":
            a, b = p.read_bytes(), q.read_bytes()
            require(len(a) == len(b) and a[:8] == b[:8] and a[64:] == b[64:],
                    "ISOLINUX changed outside its boot-info-table bytes 8..63")
        else:
            require(digest(p) == digest(q), f"Protected boot/kernel content changed: {name}")
        checked.append(name)
    return checked


def cpio_members(stream):
    """Yield newc member names and byte ranges, including the trailer."""
    while True:
        offset = stream.tell()
        header = stream.read(110)
        require(len(header) == 110 and header[:6] in (b"070701", b"070702"),
                "Expected a complete newc initramfs archive")
        size = int(header[54:62], 16)
        name_size = int(header[94:102], 16)
        require(0 < name_size <= 4096, "Invalid initramfs member name size")
        name = stream.read(name_size)
        require(len(name) == name_size and name.endswith(b"\0"), "Invalid initramfs member name")
        stream.seek(-stream.tell() % 4 + size + (-size % 4), os.SEEK_CUR)
        name = name[:-1]
        yield name, offset, stream.tell()
        if name == b"TRAILER!!!":
            require(size == 0, "Unexpected data in the initramfs trailer")
            break


def copy_range(source, destination, start, end):
    source.seek(start)
    remaining = end - start
    while remaining:
        block = source.read(min(remaining, 1024**2))
        require(block, "Initramfs archive range is truncated")
        destination.write(block)
        remaining -= len(block)


def pack_live_initrd(original, destination, scratch, files, selector):
    with original.open("rb", buffering=0) as source:
        # The source begins with uncompressed early microcode archives.
        while True:
            offset = source.tell()
            magic = source.read(6)
            source.seek(offset)
            if magic not in (b"070701", b"070702"):
                require(magic.startswith(bytes.fromhex("28b52ffd")), "Expected OEM zstd initramfs payload")
                break
            for _ in cpio_members(source):
                pass
            while source.read(1) == b"\0":
                pass
            source.seek(-1, os.SEEK_CUR)

        with (tempfile.TemporaryFile(dir=scratch) as archive,
              tempfile.TemporaryFile(dir=scratch) as updated):
            subprocess.run(["zstd", "-q", "-d", "-c"], stdin=source, stdout=archive, check=True, env=ENV)
            archive.seek(0)
            existing_selector = None
            for name, start, end in cpio_members(archive):
                if name.removeprefix(b"./") == os.fsencode(selector):
                    require(existing_selector is None, "OEM initramfs has duplicate Plymouth selectors")
                    existing_selector = (start, end)
                if name == b"TRAILER!!!":
                    trailer = start
            require(all(not block.strip(b"\0") for block in iter(lambda: archive.read(1024**2), b"")),
                    "Unexpected data after the OEM initramfs trailer")
            require(existing_selector is not None, "OEM initramfs is missing its Plymouth selector")
            copy_range(archive, updated, 0, existing_selector[0])
            copy_range(archive, updated, existing_selector[1], trailer)
            updated.flush()
            subprocess.run(["cpio", "--quiet", "-o", "-H", "newc"], cwd=scratch,
                           input=b"".join(os.fsencode(path) + b"\n" for path in files),
                           stdout=updated, check=True, env=ENV)
            updated.seek(0)
            with destination.open("xb", buffering=0) as output:
                copy_range(source, output, 0, offset)
                subprocess.run(["zstd", "-q", "-c"], stdin=updated, stdout=output, check=True, env=ENV)


def live_changes(iso_tree, updated, root):
    changes = {}
    for name in ("boot/grub/grub.cfg", "isolinux/menuentries.cfg", "isolinux/isolinux.cfg"):
        content = (iso_tree / name).read_text()
        content = content.replace("Try or Install Zorin OS", "TBA // OS - Try or Install Zorin OS")
        content = content.replace("^Try or Install Zorin OS", "^TBA // OS - Try or Install Zorin OS")
        if name == "boot/grub/grub.cfg":
            config_marker = "set color_normal="
            require(config_marker in content, "Expected GRUB colour configuration for Zorin 17.3")
            # The vendor graphical setup loads optional unsigned modules and
            # has a bare grub_platform command. Use the built-in text menu.
            content = content[content.index(config_marker):]
            content = re.sub(r"(?m)^grub_platform\s*$", "", content)
            content = content.replace("black/light-gray", "white/dark-gray")
        if name == "isolinux/isolinux.cfg":
            content = content.replace("#ff000000", "#ff0a0a0a")
        destination = updated / name
        write(destination, content)
        changes[name] = destination

    # Ventoy decompresses the live payload for its boot handoff. Keep the
    # theme files and selector inside that same compressed cpio archive.
    original = iso_tree / "casper/initrd.zstd"
    live = updated / "initrd.zstd"
    theme_path = Path("usr/share/plymouth/themes")
    with tempfile.TemporaryDirectory(prefix="tba-live-initrd-", dir=updated) as scratch:
        scratch = Path(scratch)
        shutil.copytree(root / theme_path / "tba-void", scratch / theme_path / "tba-void")
        selector = theme_path / "default.plymouth"
        (scratch / selector).symlink_to("/" + str(theme_path / "tba-void/tba-void.plymouth"))
        paths = [theme_path / "tba-void"]
        paths.extend(sorted(p.relative_to(scratch) for p in (scratch / theme_path / "tba-void").iterdir()))
        paths.append(selector)
        pack_live_initrd(original, live, scratch, paths, selector)
    changes["casper/initrd.zstd"] = live
    return changes


def assemble(profile, source, root, iso_tree, updated, evidence, output,
             work, changes, rebuilt_squash, original_boot_signature, report, runner,
             release_version="1.1.0"):
    changes.update(live_changes(iso_tree, updated, root))
    write(evidence / "rebuilt-squashfs-stat.txt", runner.run(
        [runner.tools["unsquashfs"], "-s", rebuilt_squash], "Inspecting rebuilt SquashFS", True))
    source_md5 = checksum_entries((iso_tree / "md5sum.txt").read_text(), "md5")
    require(not {"isolinux/boot.cat", "isolinux/isolinux.bin", "md5sum.txt"}.intersection(x[3] for x in source_md5),
            "Unexpected source checksum scope includes boot-patched or self-referential files")
    signature = "casper/filesystem.squashfs.gpg"
    require((iso_tree / signature).is_file(), "Expected original SquashFS signature is missing")
    checksum_lines = []
    for _, marker, original_name, name in source_md5:
        if name == signature:
            continue
        current = changes.get(name, image_path(iso_tree, name))
        checksum_lines.append(digest(current, "md5") + " " + marker + original_name)
    write(updated / "md5sum.txt", "\n".join(checksum_lines) + "\n")
    changes["md5sum.txt"] = updated / "md5sum.txt"
    output_iso = output / f"TBA-Zorin-17.3-Pro-{profile}-{release_version}-amd64.iso"
    require(not output_iso.exists(), "Output ISO already exists")
    command = [runner.tools["xorriso"], "-indev", source, "-outdev", output_iso]
    for name, path in changes.items():
        command += ["-map", path, "/" + name]
    command += ["-rm", "/" + signature, "--", "-boot_image", "any", "replay", "-commit", "-end"]
    runner.run(command, "Building a new hybrid BIOS/UEFI ISO with the original boot arrangement")
    rebuilt_boot = runner.run([runner.tools["xorriso"], "-indev", output_iso,
                                "-report_el_torito", "plain", "-report_system_area", "plain"],
                               "Checking the rebuilt BIOS/UEFI metadata", True)
    write(evidence / "rebuilt-boot-report.txt", rebuilt_boot)
    require(boot_signature(rebuilt_boot) == original_boot_signature, "Boot metadata differs beyond expected relocated sectors")
    verification = work / "iso-verification"
    runner.run([runner.tools["xorriso"], "-osirrox", "on", "-indev", output_iso,
                "-extract", "/", verification], "Reading back the generated ISO for file-integrity checks")
    require(not (verification / signature).exists(), "A stale vendor SquashFS signature remains")
    report["iso_md5_files_verified"] = verify_manifest(verification, "md5sum.txt", "md5")
    for name, changed_file in changes.items():
        require(digest(changed_file) == digest(verification / name), f"ISO readback differs: {name}")
    report["protected_boot_files_verified"] = compare_boot_files(iso_tree, verification)
    require(digest(source) == ISO_SHA256, "Original ISO changed during the build; output needs review")
    report.update(status="BUILT_AWAITING_BOOT_TESTS", output_iso=str(output_iso),
                  output_bytes=output_iso.stat().st_size, output_sha256=digest(output_iso),
                  source_iso_unchanged=True, stale_vendor_signature_removed=True,
                  signing="Custom ISO is not vendor-signed")
    write(Path(str(output_iso) + ".sha256"), report["output_sha256"] + "  " + output_iso.name + "\n")
    write_json(evidence / "build-report.json", report)
    print(json.dumps(report, indent=2), flush=True)
    return 0


def build(args, pre):
    require(os.geteuid() == 0, "--build requires a local administrator invocation; no elevation is attempted")
    project, source, kit_zip = map(Path, (pre["project"], pre["source_iso"], pre["kit_zip"]))
    base = Path(pre["work_base"])
    base.mkdir(exist_ok=True, mode=0o755)
    work = base / ("owner-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8])
    work.mkdir(mode=0o700)  # New directory only; no previous build is overwritten.
    evidence, output = work / "evidence", work / "output"
    evidence.mkdir(); output.mkdir()
    runner = Runner(work, pre["tools"])
    report = {"status": "BUILD_IN_PROGRESS", "work": str(work), "preflight": pre,
              "source_iso_unchanged": "PENDING_FINAL_HASH", "usb_written": False, "boot_tests": "NOT_PERFORMED"}
    policy = backup = None
    policy_created = False
    try:
        write_json(evidence / "preflight.json", pre)
        shutil.copyfile(Path(__file__).resolve(), evidence / "owner_build_iso.py")
        source_boot = runner.run([runner.tools["xorriso"], "-indev", source,
                                  "-report_el_torito", "plain", "-report_system_area", "plain"],
                                 "Recording original BIOS/UEFI boot metadata", True)
        write(evidence / "source-boot-report.txt", source_boot)
        original_boot_signature = boot_signature(source_boot)
        iso_tree = work / "iso-source"
        runner.run([runner.tools["xorriso"], "-osirrox", "on", "-indev", source,
                    "-extract", "/", iso_tree], "Extracting the original ISO to a new directory")
        source_squash = iso_tree / "casper/filesystem.squashfs"
        compression = squashfs_options(source_squash)
        write_json(evidence / "source-squashfs-options.json", compression)
        write(evidence / "source-squashfs-stat.txt", runner.run(
            [runner.tools["unsquashfs"], "-s", source_squash], "Inspecting original SquashFS", True))
        root = work / "rootfs"
        runner.run([runner.tools["unsquashfs"], "-strict-errors", "-no-progress", "-processors", "2",
                    "-da", "128", "-fr", "128", "-d", root, source_squash],
                   "Extracting the complete filesystem with original ownership and xattrs")
        os_release = {}
        for line in image_path(root, "etc/os-release").read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1); os_release[key] = value.strip("\"'")
        require(os_release.get("ID") == "zorin" and os_release.get("VERSION_ID") == "17"
                and os_release.get("VERSION", "").startswith("17.3"), "Extracted root is not Zorin 17.3")
        report["image_os"] = os_release
        for name, device in (("null", (1, 3)), ("zero", (1, 5)), ("random", (1, 8)), ("urandom", (1, 9))):
            s = image_path(root, "dev/" + name).stat()
            require(stat.S_ISCHR(s.st_mode) and (os.major(s.st_rdev), os.minor(s.st_rdev)) == device,
                    f"Image /dev/{name} was not faithfully extracted")
        kit_stage = work / "kit"
        kit_stage.mkdir()
        with zipfile.ZipFile(kit_zip) as archive:
            for entry in kit_entries(archive):
                destination = kit_stage / entry.filename
                if entry.is_dir():
                    destination.mkdir(parents=True, exist_ok=True)
                else:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(entry) as src, destination.open("xb") as dst:
                        shutil.copyfileobj(src, dst)
                    destination.chmod(0o755 if (entry.external_attr >> 16) & 0o111 else 0o644)
        kit = kit_stage / KIT_ROOT
        report["kit_manifest_checks"] = verify_manifest(kit, "SHA256SUMS", "sha256")
        temp_name = "tba-owner-build-" + work.name
        temporary = image_path(root, "tmp") / temp_name
        require(not temporary.exists(), "Image build staging directory already exists")
        shutil.copytree(kit, temporary)
        guest_kit = "/tmp/" + temp_name
        policy = image_path(root, "usr/sbin") / "policy-rc.d"
        backup = work / "policy-rc.d.original"
        if policy.exists() or policy.is_symlink():
            require(not policy.is_dir(), "Unexpected policy-rc.d directory")
            policy.rename(backup)
        write(policy, "#!/bin/sh\n# Temporary image-build service-start policy.\nexit 101\n", 0o755)
        policy_created = True
        audit_before = runner.native(root, ["/usr/bin/dpkg", "--audit"], "Auditing the base package state")
        write(evidence / "dpkg-audit-before.txt", audit_before)
        require(not audit_before.strip(), "Base dpkg audit is not clean; review before changing the image")
        existing = runner.native(root, ["/usr/bin/dpkg-query", "-W", "-f=${Package}\n"],
                                 "Inspecting base package names")
        require(not set(PACKAGES).intersection(existing.splitlines()), "Base already contains TBA packages")
        for name, arch in OFFLINE_PACKAGES.items():
            package = f"{guest_kit}/packages/{name}_{PACKAGE_VERSION}_{arch}.deb"
            metadata = runner.native(root, ["/usr/bin/dpkg-deb", "--show",
                "--showformat=${Package}\t${Version}\t${Architecture}\n", package], f"Checking {name} package header")
            require(metadata.strip() == f"{name}\t{PACKAGE_VERSION}\t{arch}", "Offline package metadata differs from the lock")
            runner.native(root, ["/usr/bin/dpkg", "-i", package], f"Installing {name} offline")
        runner.native(root, ["/usr/bin/python3", guest_kit + "/build_defaults_deb.py", "--profile", args.profile,
                            "--output-dir", guest_kit + "/generated-defaults"],
                      "Building defaults against Zorin's schemas and desktop sessions")
        defaults_package = f"{guest_kit}/generated-defaults/tba-zorin-defaults_{PACKAGE_VERSION}_all.deb"
        runner.native(root, ["/usr/bin/dpkg", "-i", defaults_package], "Installing target-specific defaults")
        boot_package = f"{guest_kit}/generated-defaults/tba-zorin-boot_{PACKAGE_VERSION}_all.deb"
        runner.native(root, ["/usr/bin/python3", guest_kit + "/build_boot_deb.py", boot_package],
                      "Building Plymouth, login and installer assets against the actual image")
        runner.native(root, ["/usr/bin/dpkg", "-i", boot_package], "Installing boot and login package offline")
        kernels = sorted(path.name for path in (root / "lib/modules").iterdir()
                         if (root / "boot" / ("vmlinuz-" + path.name)).is_file())
        require(kernels, "No image kernel with installed modules was found")
        report["target_kernels"] = kernels
        for kernel in kernels:
            # The live initramfs is assembled separately from the original media.
            initrd = root / "boot" / ("initrd.img-" + kernel)
            runner.native(root, ["/usr/sbin/update-initramfs", "-u" if initrd.exists() else "-c", "-k", kernel],
                          "Generating installed initramfs for " + kernel)
        audit_after = runner.native(root, ["/usr/bin/dpkg", "--audit"], "Auditing the completed image package state")
        write(evidence / "dpkg-audit-after.txt", audit_after)
        require(not audit_after.strip(), "Image dpkg audit is not clean after installation")
        package_states = runner.native(root, ["/usr/bin/dpkg-query", "-W",
            "-f=${Package}\t${Version}\t${Status}\n", *PACKAGES], "Verifying both package installation states")
        expected_states = {p + "\t" + PACKAGE_VERSION + "\tinstall ok installed" for p in PACKAGES}
        require(set(package_states.splitlines()) == expected_states, "TBA package state/version verification failed")
        write(evidence / "tba-package-states.txt", package_states)
        defaults_report = json.loads((temporary / "generated-defaults/defaults-build-report.json").read_text())
        shutil.copytree(temporary / "generated-defaults", evidence / "generated-defaults")
        report["desktop_names"] = defaults_report["desktop_names"]
        checks = defaults_report["effective_defaults_verified"]
        for check in checks:
            result = runner.native(root, ["/usr/bin/gsettings", "get", check["schema"], check["key"]],
                f"Checking installed default: {check['desktop']} / {check['key']}",
                extra_env=("GSETTINGS_BACKEND=memory", "XDG_CURRENT_DESKTOP=" + check["desktop"]))
            require(result.strip() == check["value"], "Installed image default differs from validated package")
        report["installed_default_checks"] = len(checks)
        # Restore the exact prior policy inode before packaging the filesystem.
        policy.unlink(); policy_created = False
        if backup.exists() or backup.is_symlink():
            backup.rename(policy)
        updated = work / "updated-iso-files"
        updated.mkdir()
        manifest = runner.native(root, ["/usr/bin/dpkg-query", "-W", "-f=${Package} ${Version}\n"],
                                 "Regenerating the installation package manifest")
        for package in PACKAGES:
            require(package + " " + PACKAGE_VERSION in manifest.splitlines(), "TBA package missing from manifest")
        write(updated / "filesystem.manifest", manifest)
        changes = {"casper/filesystem.manifest": updated / "filesystem.manifest"}
        for name in ("filesystem.manifest-remove", "filesystem.manifest-minimal-remove"):
            original = iso_tree / "casper" / name
            require(original.is_file(), f"Expected removal manifest is missing: {name}")
            retained = [line for line in original.read_text().splitlines()
                        if not line.split() or line.split()[0] not in PACKAGES]
            write(updated / name, "\n".join(retained) + "\n")
            changes["casper/" + name] = updated / name
        used = runner.run([runner.tools["du"], "-sx", "--block-size=1", "--exclude=" + temp_name, root],
                          "Measuring the installed filesystem", True).split()[0]
        require(used.isdigit(), "Unexpected filesystem size output")
        write(updated / "filesystem.size", used + "\n")
        changes["casper/filesystem.size"] = updated / "filesystem.size"
        rebuilt_squash = updated / "filesystem.squashfs"
        root_stat = root.stat()
        compression["args"][3] = str(args.zstd_level)
        report["output_zstd_level"] = args.zstd_level
        runner.run([runner.tools["mksquashfs"], root, rebuilt_squash, "-noappend", "-no-progress",
                    "-processors", "2", "-mem", "512M", *compression["args"],
                    "-root-mode", oct(stat.S_IMODE(root_stat.st_mode))[2:],
                    "-root-uid", str(root_stat.st_uid), "-root-gid", str(root_stat.st_gid),
                    "-e", "tmp/" + temp_name],
                   "Building the customized SquashFS while retaining per-file ownership and xattrs")
        changes["casper/filesystem.squashfs"] = rebuilt_squash
        return assemble(args.profile, source, root, iso_tree, updated, evidence, output,
                        work, changes, rebuilt_squash, original_boot_signature, report, runner)
    except BaseException as error:
        report.update(status="BUILD_FAILED", error=str(error), output_requires_review=True)
        write_json(evidence / "build-report.json", report)
        raise
    finally:
        try:
            if policy_created and policy is not None:
                # Only undo our temporary policy in this newly created rootfs.
                if policy.exists() or policy.is_symlink():
                    policy.unlink()
                if backup is not None and (backup.exists() or backup.is_symlink()):
                    backup.rename(policy)
        finally:
            if not runner.log.closed:
                runner.log.close()
            # Also expose failed-build evidence to the project owner. Never
            # change ownership inside rootfs, including its device nodes.
            owner = project.stat()
            for path in (work, output, evidence, work / "build.log"):
                if path.exists() and not path.is_symlink():
                    os.chown(path, owner.st_uid, owner.st_gid)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preflight", action="store_true", help="Read-only checks (the default)")
    mode.add_argument("--build", action="store_true", help="Create a new build; requires local administrator execution")
    parser.add_argument("--project", type=Path, default=PROJECT)
    parser.add_argument("--iso", type=Path, help="Verified source ISO; the pinned hash and size remain mandatory")
    parser.add_argument("--kit-zip", type=Path, help="Verified integration kit; its pinned hash remains mandatory")
    parser.add_argument("--zstd-level", type=int, choices=(3, 15), default=3,
                        help="Output squashfs compression level")
    parser.add_argument("--release-lock", type=Path, required=True, help="External kit and package SHA-256 lock")
    parser.add_argument("--profile", choices=("void-black", "redline", "signal", "blackout"), default="void-black")
    args = parser.parse_args()
    try:
        if args.build:
            require(os.geteuid() == 0, "--build must be run locally as administrator; no elevation is attempted")
        checked = preflight(args)
        if args.build:
            return build(args, checked)
        print(json.dumps(checked, indent=2))
        return 0
    except (BuildError, OSError, ValueError, zipfile.BadZipFile, KeyError) as error:
        print("TBA build stopped: " + str(error), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("TBA build interrupted; any created work directory has been retained.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
