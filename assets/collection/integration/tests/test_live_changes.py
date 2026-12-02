"""Verify local assembly without reprocessing or booting the OEM image."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "owner_build_iso.py"
SPEC = spec_from_file_location("owner_build_iso", SOURCE)
BUILDER = module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)


class LiveChangesTests(unittest.TestCase):
    def test_keeps_early_microcode_and_packs_the_theme_inside_the_zstd_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sources = root / "source"
            updated = root / "updated"
            image_root = root / "image"
            brand = image_root / "usr/share/plymouth/themes/tba-void/tba-void.plymouth"
            BUILDER.write(brand, "[Plymouth Theme]\n")
            grub_path = "boot/grub/grub.cfg"
            grub = (
                "insmod gfxmenu\nset color_normal=white/black\n"
                "grub_platform\n"
                "menuentry \"Try or Install Zorin OS\" {\n"
                " linux /casper/vmlinuz quiet splash nomodeset ---\n}\n"
            )
            BUILDER.write(sources / grub_path, grub)
            BUILDER.write(sources / "isolinux/menuentries.cfg", "  MENU LABEL ^Try or Install Zorin OS\n")
            BUILDER.write(sources / "isolinux/isolinux.cfg", "MENU BACKGROUND #ff000000\n")
            microcode = root / "microcode"
            BUILDER.write(microcode / "early_cpio", "early microcode marker\n")
            early = subprocess.check_output(
                ["cpio", "--quiet", "-o", "-H", "newc"], cwd=microcode, input=b"early_cpio\n",
            )
            oem = root / "oem"
            BUILDER.write(oem / "scripts/casper", "original casper script\n")
            themes = oem / "usr/share/plymouth/themes"
            themes.mkdir(parents=True)
            (themes / "default.plymouth").symlink_to("/usr/share/plymouth/themes/zorin-logo/zorin-logo.plymouth")
            main = subprocess.check_output(
                ["cpio", "--quiet", "-o", "-H", "newc"],
                cwd=oem,
                input="".join(f"{p.relative_to(oem)}\n" for p in sorted(oem.rglob("*"))).encode(),
            )
            compressed = subprocess.check_output(["zstd", "-q", "-c"], input=main)
            initrd = sources / "casper/initrd.zstd"
            initrd.parent.mkdir()
            initrd.write_bytes(early + compressed)

            changes = BUILDER.live_changes(sources, updated, image_root)
            menu = changes[grub_path].read_text()
            self.assertNotIn("insmod gfxmenu", menu)
            self.assertNotIn("grub_platform\n", menu)
            self.assertIn("TBA // OS - Try or Install Zorin OS", menu)
            self.assertIn(" linux /casper/vmlinuz quiet splash nomodeset ---\n", menu)
            self.assertIn("#ff0a0a0a", changes["isolinux/isolinux.cfg"].read_text())
            live = changes["casper/initrd.zstd"].read_bytes()
            self.assertEqual(live[:len(early)], early)
            unpacked = subprocess.run(["zstd", "-q", "-d", "-c"], input=live[len(early):], capture_output=True)
            self.assertEqual(unpacked.returncode, 0, unpacked.stderr.decode())
            entries = subprocess.check_output(["cpio", "--quiet", "-t"], input=unpacked.stdout).splitlines()
            self.assertEqual(entries.count(b"usr/share/plymouth/themes/default.plymouth"), 1)
            extracted = root / "verification"
            extracted.mkdir()
            subprocess.run(
                ["cpio", "--quiet", "-idm", "--unconditional"],
                input=unpacked.stdout, cwd=extracted, check=True,
            )
            self.assertEqual((extracted / "scripts/casper").read_text(), "original casper script\n")
            selector = extracted / "usr/share/plymouth/themes/default.plymouth"
            self.assertEqual(
                str(selector.readlink()), "/usr/share/plymouth/themes/tba-void/tba-void.plymouth",
            )
            self.assertEqual(
                (extracted / "usr/share/plymouth/themes/tba-void/tba-void.plymouth").read_bytes(),
                brand.read_bytes(),
            )
            self.assertEqual((sources / grub_path).read_text(), grub)


if __name__ == "__main__":
    unittest.main()
