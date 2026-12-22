"""The disk guard against the disk layout measured on the ZBook on 21 December 2026."""
import contextlib
import importlib.machinery
import importlib.util
import io
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

SCRIPT = pathlib.Path(__file__).parents[1] / "profiles/zbook-fury-15-g8/rootfs/usr/local/sbin/tba-target-disk"
sys.dont_write_bytecode = True       # nothing extra in rootfs/, that folder goes into the image
loader = importlib.machinery.SourceFileLoader("guard", str(SCRIPT))
guard = importlib.util.module_from_spec(importlib.util.spec_from_loader("guard", loader))
loader.exec_module(guard)

ESP, MSR = "c12a7328-f81f-11d2-ba4b-00a0c93ec93b", "e3c9e316-0b5c-4db8-817d-f92df00215ae"
DATA, WINRE = "ebd0a0a2-b9e5-4433-87c0-68b6b72699c7", "de94bba4-06d1-4d40-a16a-bfd50179d6ac"


def part(name, parttype=None, fstype=None, mounts=(None,), label=None):
    return {"name": name, "type": "part", "size": 10**9, "fstype": fstype, "parttype": parttype,
            "label": label, "mountpoints": list(mounts)}


def disk(name, model, tran="nvme", size=1000204886016, children=(), **extra):
    return {"name": name, "type": "disk", "size": size, "model": model, "tran": tran, "ro": False, "fstype": None,
            "parttype": None, "label": None, "mountpoints": [None], "children": list(children), **extra}


def zbook():
    return [
        disk("nvme0n1", "SAMSUNG MZVLW1T0HMLH-00000", children=[
            part("nvme0n1p1", MSR), part("nvme0n1p2", ESP, "vfat"), part("nvme0n1p3", MSR),
            part("nvme0n1p4", DATA, "BitLocker"), part("nvme0n1p5", WINRE, "ntfs")]),
        disk("nvme1n1", "Samsung SSD 980 PRO with Heatsink 1TB", children=[
            part("nvme1n1p1", ESP, "vfat"), part("nvme1n1p2", MSR), part("nvme1n1p3", DATA, "ntfs"),
            part("nvme1n1p4", WINRE, "ntfs"), part("nvme1n1p5", DATA), part("nvme1n1p6", DATA)]),
        disk("nvme2n1", "CT1000P3PSSD8", children=[part("nvme2n1p1", DATA, "BitLocker")]),
        disk("nvme3n1", "CT1000P3PSSD8", children=[part("nvme3n1p1", MSR), part("nvme3n1p2", DATA)]),
    ]


STICK = disk("sda", "Ultra Fit", "usb", 128 * 10**9, [part("sda1", DATA, "exfat", label="Ventoy")])


def choose(disks, *answers):
    with mock.patch("builtins.input", side_effect=answers), contextlib.redirect_stdout(io.StringIO()):
        return guard.choose(disks)


class Guard(unittest.TestCase):
    def test_no_windows_disk_can_be_chosen(self):
        for d in zbook():
            self.assertIn("Windows partitions", guard.refusal(d), d["name"])
        with self.assertRaisesRegex(SystemExit, "No suitable disk"):
            choose(zbook() + [STICK])

    def test_empty_external_ssd_is_the_only_choice(self):
        ssd = disk("sdb", "Portable SSD", "usb")
        self.assertEqual(choose(zbook() + [STICK, ssd], "1")["name"], "sdb")

    def test_used_external_ssd_needs_the_word_erase(self):
        ssd = disk("sdb", "Portable SSD", "usb", children=[part("sdb1", DATA, "exfat")])
        self.assertEqual(choose(zbook() + [ssd], "1", "ERASE")["name"], "sdb")
        with self.assertRaises(SystemExit):
            choose(zbook() + [ssd], "1", "yes")

    def test_emptied_internal_disk_is_allowed(self):
        disks = zbook()
        disks[1]["children"] = []
        self.assertEqual(choose(disks, "1")["name"], "nvme1n1")

    def test_live_medium_small_mounted_and_readonly_disks_are_refused(self):
        self.assertIn("installer", guard.refusal(STICK))
        written = disk("sda", "Stick", "usb", children=[part("sda1", mounts=["/cdrom"])])
        self.assertIn("installer", guard.refusal(written))
        self.assertIn("100 GB", guard.refusal(disk("sdb", "Small", "usb", 64 * 10**9)))
        self.assertIn("mounted", guard.refusal(disk("sdb", "Busy", "usb", children=[part("sdb1", mounts=["/media/x"])])))
        self.assertIn("read-only", guard.refusal(disk("sdb", "Locked", "usb", ro=True)))

    def test_wrong_or_empty_answer_stops(self):
        for answer in ("", "0", "2", "sdb", "-1"):
            with self.assertRaises(SystemExit):
                choose([disk("sdb", "Portable SSD", "usb")], answer)

    def run_main(self, disks, detach):
        """Runs the guard as root in a live session with this machine; returns what was detached."""
        state, gone = list(disks), []

        def fake_detach(d):
            gone.append(d["name"])
            if detach:
                state[:] = [x for x in state if x["name"] != d["name"]]
            return detach
        with mock.patch.object(guard, "disks", lambda: list(state)), mock.patch.object(guard, "detach", fake_detach), \
                mock.patch("os.geteuid", return_value=0), mock.patch("os.path.isdir", return_value=True), \
                mock.patch("sys.argv", ["x"]), mock.patch("builtins.input", side_effect=["1"]), \
                contextlib.redirect_stdout(io.StringIO()):
            guard.main()
        return gone

    def test_all_windows_disks_are_detached_and_the_stick_stays(self):
        gone = self.run_main(zbook() + [STICK, disk("sdb", "Portable SSD", "usb")], True)
        self.assertEqual(gone, ["nvme0n1", "nvme1n1", "nvme2n1", "nvme3n1"])

    def test_failed_detach_forbids_the_install(self):
        with self.assertRaisesRegex(SystemExit, "Do NOT install"):
            self.run_main(zbook() + [disk("sdb", "Portable SSD", "usb")], False)

    def test_sysfs_paths(self):
        with tempfile.TemporaryDirectory() as root:
            root = os.path.realpath(root)
            pci = f"{root}/devices/pci0000:00/0000:04:00.0"
            os.makedirs(f"{pci}/nvme/nvme0/nvme0n1")
            os.symlink("../../../0000:04:00.0", f"{pci}/nvme/nvme0/device")
            os.symlink("../../nvme0", f"{pci}/nvme/nvme0/nvme0n1/device")
            subsys = f"{root}/devices/virtual/nvme-subsystem/nvme-subsys1"
            os.makedirs(f"{subsys}/nvme1n1")
            os.symlink("..", f"{subsys}/nvme1n1/device")
            os.symlink(f"{pci}/nvme/nvme0", f"{subsys}/nvme1")
            usb = f"{root}/devices/usb1/host0/target0:0:0/0:0:0:0"
            os.makedirs(f"{usb}/block/sda")
            os.symlink("../../../0:0:0:0", f"{usb}/block/sda/device")
            os.makedirs(f"{root}/block")
            for name, path in (("nvme0n1", f"{pci}/nvme/nvme0/nvme0n1"), ("nvme1n1", f"{subsys}/nvme1n1"),
                               ("sda", f"{usb}/block/sda")):
                os.symlink(path, f"{root}/block/{name}")
            self.assertEqual(guard.control_file("nvme0n1", root), f"{pci}/remove")
            self.assertEqual(guard.control_file("nvme1n1", root), f"{pci}/remove")
            self.assertEqual(guard.control_file("sda", root), f"{usb}/delete")


if __name__ == "__main__":
    unittest.main()
