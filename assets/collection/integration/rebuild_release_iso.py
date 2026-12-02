#!/usr/bin/env python3
"""Update the verified 1.1.0 root overlay in the offline release-build VM."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile

import owner_build_iso as builder

RELEASE = "1.1.1"
PRIOR_SHA256 = "d4b44fe2facb51c0397dd0d31e598a4207d91ff3c10a135583d206673c8bdf51"
AI_PACKAGE = "tba-ai-tools"
AI_VERSION = "1.1.1-1"


def package_states(runner, root):
    return runner.native(root, ["/usr/bin/dpkg-query", "-W",
        "-f=${Package}\t${Version}\t${Status}\n", *builder.PACKAGES],
        "Verifying the five TBA package states")


def build(args):
    builder.require(os.geteuid() == 0, "Run as administrator inside the offline build VM")
    paths = {key: builder.no_symlink_path(value) for key, value in vars(args).items()}
    source, prior = paths["source"], paths["prior"]
    root, oem_tree, prior_tree = paths["root"], paths["oem_tree"], paths["prior_tree"]
    output, work = paths["output"], paths["work"]
    ai_deb, lock_path = paths["ai_deb"], paths["lock"]
    lock = json.loads(lock_path.read_text())
    builder.require(lock["release_version"] == RELEASE and set(lock["packages"]) == set(builder.PACKAGES),
                    "Incomplete or unexpected release inputs")
    builder.require(builder.digest(source) == builder.ISO_SHA256 and builder.digest(prior) == PRIOR_SHA256,
                    "OEM or retained candidate image hash differs")
    builder.require(lock["prior_iso_sha256"] == PRIOR_SHA256, "Lock refers to a different parent image")
    ai_locked = lock["packages"][AI_PACKAGE]
    builder.require(ai_locked["version"] == AI_VERSION and builder.digest(ai_deb) == ai_locked["sha256"],
                    "Catalog package does not match the release lock")
    builder.require(output.is_dir() and not any(output.iterdir()), "Release output directory is not empty")
    builder.require(os.path.ismount(root) and os.path.ismount(oem_tree) and os.path.ismount(prior_tree),
                    "Expected an isolated root-overlay mount and two read-only ISO trees")
    builder.require(re.fullmatch(r"[a-f0-9]{40}", lock["source_commit"]) is not None,
                    "Expected the source commit in the release lock")
    tools = {name: shutil.which(name, path=builder.ENV["PATH"]) for name in builder.TOOLS}
    builder.require(all(tools.values()), "Missing offline release build tools")
    report = {"release_version": RELEASE, "profile": "void-black", "status": "BUILD_IN_PROGRESS",
              "prior_iso_sha256": PRIOR_SHA256, "source_iso_sha256": builder.ISO_SHA256,
              "inputs_lock_sha256": builder.digest(lock_path), "source_commit": lock["source_commit"],
              "packages": lock["packages"], "squashfs_zstd_level": 3}
    evidence = work / "evidence"
    updated = work / "updated-iso-files"
    for directory in (evidence, updated):
        directory.mkdir()
    runner = builder.Runner(work, tools)
    template = "{package}\t{version}\tinstall ok installed"
    try:
        expected_before = {template.format(package=p, version=builder.PACKAGE_VERSION) for p in builder.PACKAGES}
        builder.require(set(package_states(runner, root).splitlines()) == expected_before,
                        "Root overlay does not contain the retained package set")
        audit = runner.native(root, ["/usr/bin/dpkg", "--audit"], "Auditing retained packages")
        builder.require(not audit.strip(), "The retained package state needs repair")
        policy = root / "usr/sbin/policy-rc.d"
        builder.require(not policy.exists() and not policy.is_symlink(), "Unexpected retained policy-rc.d")
        with tempfile.TemporaryDirectory(prefix="tba-update-", dir=root / "tmp") as directory:
            package = Path(directory) / ai_deb.name
            shutil.copyfile(ai_deb, package)
            guest = "/" + package.relative_to(root).as_posix()
            metadata = runner.native(root, ["/usr/bin/dpkg-deb", "--show",
                "--showformat=${Package}\t${Version}\t${Architecture}\n", guest],
                "Reading the locked catalog package header")
            builder.require(metadata.strip() == f"{AI_PACKAGE}\t{AI_VERSION}\tall", "Wrong package header")
            builder.write(policy, "#!/bin/sh\nexit 101\n", 0o755)
            try:
                runner.native(root, ["/usr/bin/dpkg", "-i", guest], "Upgrading the catalog in the overlay")
            finally:
                policy.unlink()
        expected_after = {template.format(package=p, version=record["version"])
                          for p, record in report["packages"].items()}
        states = package_states(runner, root)
        builder.require(set(states.splitlines()) == expected_after, "Release package state differs from lock")
        builder.write(evidence / "tba-package-states.txt", states)
        audit = runner.native(root, ["/usr/bin/dpkg", "--audit"], "Auditing release packages")
        builder.require(not audit.strip(), "Release dpkg audit did not pass")
        builder.write(evidence / "dpkg-audit-after.txt", audit)
        manifest = runner.native(root, ["/usr/bin/dpkg-query", "-W",
            "-f=${Package} ${Version}\n"], "Regenerating installer package inventory")
        manifest_rel = "casper/filesystem.manifest"
        old_manifest = (prior_tree / manifest_rel).read_text().splitlines()
        expected_manifest = set(old_manifest) - {f"{AI_PACKAGE} {builder.PACKAGE_VERSION}"} | {f"{AI_PACKAGE} {AI_VERSION}"}
        builder.require(set(manifest.splitlines()) == expected_manifest, "Unexpected installed package changes")
        builder.write(updated / "filesystem.manifest", manifest)
        changes = {manifest_rel: updated / "filesystem.manifest"}
        for name in ("filesystem.manifest-remove", "filesystem.manifest-minimal-remove"):
            changes["casper/" + name] = prior_tree / "casper" / name
        size = runner.run([tools["du"], "-s", "-x", "--block-size=1", root], "Measuring release filesystem", True)
        builder.write(updated / "filesystem.size", size.split()[0] + "\n")
        changes["casper/filesystem.size"] = updated / "filesystem.size"
        squash = updated / "filesystem.squashfs"
        compression = builder.squashfs_options(oem_tree / "casper/filesystem.squashfs")["args"]
        compression[3] = "3"
        mode = root.stat()
        runner.run([tools["mksquashfs"], root, squash, "-noappend", "-no-progress", "-processors", "2",
                    "-mem", "512M", *compression, "-root-mode", f"{stat.S_IMODE(mode.st_mode):o}",
                    "-root-uid", str(mode.st_uid), "-root-gid", str(mode.st_gid)],
                   "Repacking the verified overlay without altering the 1.1.0 base")
        changes["casper/filesystem.squashfs"] = squash
        original_boot = runner.run([tools["xorriso"], "-indev", source, "-report_el_torito", "plain",
            "-report_system_area", "plain"], "Reading the locked OEM boot catalog", True)
        builder.write(evidence / "source-boot-report.txt", original_boot)
        return builder.assemble("void-black", source, root, oem_tree, updated, evidence, output,
                                work, changes, squash, builder.boot_signature(original_boot), report, runner,
                                release_version=RELEASE)
    except BaseException as error:
        report.update(status="BUILD_FAILED", error=str(error))
        builder.write_json(evidence / "build-report.json", report)
        raise
    finally:
        runner.log.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("source", "prior", "root", "oem-tree", "prior-tree", "output", "work", "ai-deb", "lock"):
        parser.add_argument("--" + argument, required=True, type=Path)
    raise SystemExit(build(parser.parse_args()))
