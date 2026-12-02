#!/usr/bin/env python3
"""Recover this retained guest build after the known live-assembly import error.

Run in the networkless build VM only. Repack after a locked CLI package
replacement. Preserve the failed report, compressed stage and build log.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile
import zipfile

import owner_build_iso as builder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--iso", type=Path, required=True)
    parser.add_argument("--kit-zip", type=Path, required=True)
    parser.add_argument("--release-lock", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--repair-boot", action="store_true", help="Generate and install the verified boot and login package")
    args = parser.parse_args()
    args.profile = "void-black"
    builder.require(os.getuid() == 0, "Run within the authorized guest")
    checked = builder.preflight(args, min_free=30 * 1024**3)
    checkpoint = builder.no_symlink_path(args.checkpoint)
    builder.require(checkpoint.parent == Path(checked["work_base"]), "Checkpoint must be under the project's build directory")
    previous = json.loads((checkpoint / "evidence/build-report.json").read_text())
    builder.require(previous["status"] == "BUILD_FAILED" and previous["error"] == "name 'tempfile' is not defined",
                    "This recovery requires the known, retained assembly failure")
    builder.require(previous["preflight"]["source_sha256"] == checked["source_sha256"],
                    "Checkpoint used a different source ISO")
    root = checkpoint / "rootfs"
    iso_tree = checkpoint / "iso-source"
    original_stage = checkpoint / "updated-iso-files"
    builder.require((original_stage / "filesystem.squashfs").is_file(), "No retained SquashFS")
    work = Path(tempfile.mkdtemp(prefix="resume-void-black-", dir=checked["work_base"]))
    evidence = work / "evidence"
    output = work / "output"
    updated = work / "updated-iso-files"
    for path in (evidence, output, updated):
        path.mkdir()
    runner = builder.Runner(work, checked["tools"])
    report = {**previous, "status": "BUILD_IN_PROGRESS", "work": str(work), "preflight": checked,
              "resumed_from": str(checkpoint), "output_zstd_level": 3}
    report.pop("error", None)
    report.pop("output_requires_review", None)
    try:
        shutil.copytree(checkpoint / "evidence/generated-defaults", evidence / "generated-defaults")
        src = Path(checked["source_iso"])
        original_boot = runner.run([checked["tools"]["xorriso"], "-indev", src, "-report_el_torito", "plain",
                                    "-report_system_area", "plain"], "Checking source boot catalog", True)
        builder.write(evidence / "source-boot-report.txt", original_boot)
        lock = json.loads(args.release_lock.read_text())
        with tempfile.TemporaryDirectory(prefix="tba-verified-packages-", dir=root / "tmp") as scratch:
            with zipfile.ZipFile(args.kit_zip) as archive:
                for package, arch in (("tba-ai-cli", "amd64"), ("tba-zorin-assets", "all")):
                    package_name = f"{package}_{builder.PACKAGE_VERSION}_{arch}.deb"
                    relative = f"packages/{package_name}"
                    target = Path(scratch) / package_name
                    with archive.open(f"{builder.KIT_ROOT}/{relative}") as staged, target.open("xb") as stream:
                        shutil.copyfileobj(staged, stream, 1024**2)
                    builder.require(builder.digest(target) == lock["packages"][relative],
                                    f"Replacement package failed its locked checksum: {package}")
                    guest_package = "/" + target.relative_to(root).as_posix()
                    metadata = runner.native(root, ["/usr/bin/dpkg-deb", "--show",
                        "--showformat=${Package}\t${Version}\t${Architecture}\n", guest_package],
                        f"Checking locked {package} package")
                    builder.require(metadata.strip() == f"{package}\t{builder.PACKAGE_VERSION}\t{arch}",
                                    f"Unexpected replacement package metadata: {package}")
                    runner.native(root, ["/usr/bin/dpkg", "-i", guest_package],
                                  f"Installing locked {package} replacement without network")
        if args.repair_boot:
            with tempfile.TemporaryDirectory(prefix="tba-verified-boot-", dir=root / "tmp") as draft:
                draft = Path(draft)
                (draft / "tools").mkdir()
                inputs = ("build_boot_deb.py", "tools/glib-compile-resources")
                with zipfile.ZipFile(args.kit_zip) as archive:
                    for relative in inputs:
                        with archive.open(f"{builder.KIT_ROOT}/{relative}") as source, (draft / relative).open("xb") as output_file:
                            shutil.copyfileobj(source, output_file, 1024**2)
                (draft / inputs[1]).chmod(0o755)
                guest_draft = "/" + draft.relative_to(root).as_posix()
                filename = f"tba-zorin-boot_{builder.PACKAGE_VERSION}_all.deb"
                runner.native(root, ["/usr/bin/python3", f"{guest_draft}/build_boot_deb.py", f"{guest_draft}/{filename}"],
                              "Generating a GRUB-syntax-checked boot package in the target")
                runner.native(root, ["/usr/bin/dpkg", "-i", f"{guest_draft}/{filename}"],
                              "Installing the corrected boot package without network")
                shutil.copyfile(draft / filename, evidence / "generated-defaults" / filename)
            for kernel in report["target_kernels"]:
                runner.native(root, ["/usr/sbin/update-initramfs", "-u", "-k", kernel],
                              "Refreshing the installed initramfs after boot package replacement")
            report["boot_package_grub_syntax_checked"] = True
        audit = runner.native(root, ["/usr/bin/dpkg", "--audit"], "Auditing corrected package state")
        builder.write(evidence / "dpkg-audit-after.txt", audit)
        builder.require(not audit.strip(), "Package audit after corrected CLI install was not clean")
        states = runner.native(root, ["/usr/bin/dpkg-query", "-W", "-f=${Package}\t${Version}\t${Status}\n",
                                      *builder.PACKAGES], "Confirming retained package names and versions")
        builder.require(set(states.splitlines()) == {p + "\t" + builder.PACKAGE_VERSION + "\tinstall ok installed"
                                                    for p in builder.PACKAGES}, "Image package states differ")
        builder.write(evidence / "tba-package-states.txt", states)
        pref = root / "etc/gemini-cli/settings.json"
        builder.require(pref.is_file() and pref.parent.stat().st_mode & 0o022 == 0 and
                        json.loads(pref.read_text())["general"]["enableAutoUpdate"] is False,
                        "Gemini system update setting must be root-owned and protected")
        builder.require(pref.stat().st_uid == 0 and pref.parent.stat().st_uid == 0,
                        "Gemini system settings ownership differs")
        changes = {}
        for name in ("filesystem.manifest", "filesystem.manifest-remove", "filesystem.manifest-minimal-remove"):
            shutil.copyfile(original_stage / name, updated / name)
            changes["casper/" + name] = updated / name
        build_staging = [p for p in (root / "tmp").glob("tba-owner-build-*") if p.is_dir()]
        builder.require(len(build_staging) == 1, "Expected exactly one private build staging directory")
        excluded = build_staging[0].relative_to(root).as_posix()
        payload_size = runner.run([checked["tools"]["du"], "-sx", "--block-size=1",
                                   "--exclude=" + build_staging[0].name, root], "Measuring the corrected filesystem",
                                  capture=True).split()[0]
        builder.require(payload_size.isdigit(), "Invalid image size")
        builder.write(updated / "filesystem.size", payload_size + "\n")
        changes["casper/filesystem.size"] = updated / "filesystem.size"
        squash = updated / "filesystem.squashfs"
        compression = builder.squashfs_options(iso_tree / "casper/filesystem.squashfs")["args"]
        compression[3] = "3"
        mode = root.stat()
        runner.run([checked["tools"]["mksquashfs"], root, squash, "-noappend", "-no-progress",
                    "-processors", "2", "-mem", "512M", *compression,
                    "-root-mode", f"{stat.S_IMODE(mode.st_mode):o}", "-root-uid", str(mode.st_uid),
                    "-root-gid", str(mode.st_gid), "-e", excluded],
                   "Repacking candidate at zstd level 3 with original xattrs and device nodes")
        changes["casper/filesystem.squashfs"] = squash
        return builder.assemble(args.profile, src, root, iso_tree, updated, evidence, output, work,
                                changes, squash, builder.boot_signature(original_boot), report, runner)
    except BaseException as error:
        report.update(status="BUILD_FAILED", error=str(error), output_requires_review=True)
        builder.write_json(evidence / "build-report.json", report)
        raise
    finally:
        runner.log.close()


if __name__ == "__main__":
    raise SystemExit(main())
