"""Focused installation safety tests; no live desktop settings are touched."""
import argparse
import importlib.util
import json
from pathlib import Path
import tempfile
import os
import subprocess
import shutil
import unittest
from unittest import mock

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts/tba_desktop.py"
SPEC = importlib.util.spec_from_file_location("tba_desktop", MODULE_PATH)
tba = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tba)


class FakeSettings:
    available = True

    def __init__(self):
        self.values = {
            ("org.gnome.desktop.background", "picture-uri"): "'file:///original.png'",
            ("org.gnome.desktop.background", "picture-uri-dark"): "'file:///original-dark.png'",
            ("org.gnome.desktop.background", "picture-options"): "'scaled'",
            ("org.gnome.desktop.interface", "color-scheme"): "'default'",
            ("org.gnome.desktop.interface", "icon-theme"): "'Zorin'",
            ("org.gnome.desktop.interface", "cursor-theme"): "'Zorin'",
            ("org.gnome.desktop.interface", "gtk-theme"): "'ZorinBlue-Dark'",
            ("org.gnome.desktop.sound", "theme-name"): "'freedesktop'",
            ("org.gnome.shell.extensions.user-theme", "name"): "''",
        }
        self.initial = dict(self.values)
        self.fail_key = None
        self.fail_once = False
        self.locked = set()
        self.extension_enabled = False

    def exists(self, schema, key):
        return (schema, key) in self.values

    def writable(self, schema, key):
        return (schema, key) not in self.locked

    def get(self, schema, key):
        if not self.exists(schema, key):
            raise tba.DesktopError("Missing fake setting")
        return self.values[schema, key]

    def set(self, schema, key, value):
        if key == self.fail_key:
            if self.fail_once:
                self.fail_key = None
            raise tba.DesktopError("Injected settings failure")
        self.values[schema, key] = value

    def shell_enabled(self):
        return self.extension_enabled


def args(profile="redline", **extra):
    values = dict(profile=profile, dry_run=False, gtk3=False, shell=False, sounds=False, terminal=False)
    values.update(extra)
    return argparse.Namespace(**values)


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.root = self.base / "package"
        self.root.mkdir()
        self.paths = tba.Paths(self.base / "data", self.base / "state")
        self.settings = FakeSettings()
        self.engine = tba.Engine(self.root, self.paths, self.settings)
        profiles = {}
        for name in ("redline", "signal", "blackout"):
            title = name.capitalize()
            profiles[name] = {"name": title, "wallpaper": f"wallpapers/{name}.png", "theme": f"TBA-{title}", "icon_theme": f"TBA-{title}"}
            self.write(f"wallpapers/{name}.png", b"artwork-" + name.encode())
            self.write(f"themes/TBA-{title}/gtk-3.0/gtk.css", b"/* theme */")
            self.write(f"icons/TBA-{title}/index.theme", b"[Icon Theme]\nName=TBA\n")
        self.write("profiles.json", json.dumps({"version": tba.VERSION, "profiles": profiles}).encode())
        self.write("docs/SHOWCASE.html", b"<!doctype html><title>TBA</title>")
        self.write("sounds/TBA/index.theme", b"[Sound Theme]\nName=TBA\n")
        self.write("sounds/TBA/stereo/message.oga", b"not-an-actual-audio-test")
        self.write_manifest()

    def write_manifest(self):
        files = sorted(str(path.relative_to(self.root)) for path in self.root.rglob("*")
                       if (path.is_file() or path.is_symlink()) and path.name != "desktop-payload.json")
        self.write("desktop-payload.json", json.dumps({"files": files}).encode())

    def test_ignores_unlisted_sparse_and_private_files(self):
        for name in ("iso/install.iso", "build/guest.qcow2", "support/private.txt",
                     "wallpapers/unlisted.png", "extra.bin"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("wb") as stream:
                stream.truncate(5 * 1024**3)
        with mock.patch.object(Path, "read_bytes", side_effect=AssertionError("Whole-file read")):
            self.engine.install(args(dry_run=True))
            self.engine.install(args())
        self.assertFalse((self.paths.payload / "iso").exists())
        self.assertFalse((self.paths.payload / "build").exists())
        self.assertFalse((self.paths.payload / "support").exists())
        self.assertFalse((self.paths.payload / "wallpapers/unlisted.png").exists())
        self.assertFalse((self.paths.payload / "extra.bin").exists())

    def test_refuses_oversized_manifest_payload_before_writing(self):
        with (self.root / "wallpapers/redline.png").open("wb") as stream:
            stream.truncate(5 * 1024**3)
        with mock.patch.object(Path, "read_bytes", side_effect=AssertionError("Whole-file read")):
            with self.assertRaisesRegex(tba.DesktopError, "payload exceeds"):
                self.engine.install(args(dry_run=True))
        self.assertFalse(self.paths.data.exists())

    def test_rejects_out_of_scope_manifest_paths(self):
        for name in ("wallpapers/../outside.png", "iso/install.iso", "/etc/passwd"):
            with self.subTest(name=name):
                self.write("desktop-payload.json", json.dumps({"files": [name]}).encode())
                with self.assertRaisesRegex(tba.DesktopError, "Invalid payload path"):
                    self.engine.install(args(dry_run=True))
                self.assertFalse(self.paths.data.exists())


    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, data):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


    def test_void_black_is_cli_default(self):
        actual = tba.parser().parse_args(["install"])
        self.assertEqual(actual.profile, "void-black")
        self.assertEqual(actual.wallpaper, "vector")

    def test_cursor_preference_switch_and_restore(self):
        key = ("org.gnome.desktop.interface", "cursor-theme")
        self.engine.install(args(cursor=True))
        self.assertEqual(self.settings.get(*key), "'TBA-Redline'")
        self.engine.install(args("signal", cursor=True))
        self.assertEqual(self.settings.get(*key), "'TBA-Signal'")
        self.assertFalse(self.engine.restore()["conflicts"])
        self.assertEqual(self.settings.get(*key), "'Zorin'")

    def test_wrapper_paths_with_spaces_and_apostrophe(self):
        source = MODULE_PATH.parent.parent
        extract = self.base / "TBA's desktop (test)"
        (extract / "scripts").mkdir(parents=True)
        shutil.copyfile(MODULE_PATH, extract / "scripts/tba_desktop.py")
        fake = self.base / "bin"
        fake.mkdir()
        python = fake / "python3"
        python.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
        python.chmod(0o755)
        env = {**os.environ, "PATH": str(fake) + ":" + os.environ["PATH"]}
        for wrapper, verb in (("install.sh", "install"), ("uninstall.sh", "restore")):
            target = extract / wrapper
            shutil.copyfile(source / wrapper, target)
            result = subprocess.check_output(["bash", target, "--dry-run"], cwd=self.base,
                                             env=env, text=True)
            self.assertEqual(result.splitlines(), [str(extract / "scripts/tba_desktop.py"), verb, "--dry-run"])

    def test_dry_run_does_not_write_or_change_settings(self):
        result = self.engine.install(args(dry_run=True))
        self.assertTrue(result["dry_run"])
        self.assertGreater(result["files"], 0)
        self.assertFalse(self.paths.data.exists())
        self.assertFalse(self.paths.state.exists())
        self.assertEqual(self.settings.values, self.settings.initial)

    def test_install_and_restore_new_files_and_original_settings(self):
        result = self.engine.install(args())
        self.assertGreater(result["files"], 0)
        self.assertTrue((self.paths.payload / "wallpapers/redline.png").is_file())
        self.assertEqual(self.settings.get("org.gnome.desktop.interface", "icon-theme"), "'TBA-Redline'")
        restored = self.engine.restore()
        self.assertFalse(restored["conflicts"])
        self.assertEqual(self.settings.values, self.settings.initial)
        self.assertFalse(self.paths.payload.exists())
        self.assertEqual(self.engine.load_state()["status"], "restored")

    def test_existing_file_contents_and_mode_are_restored(self):
        target = self.paths.data / "icons/TBA-Redline/index.theme"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"user original")
        target.chmod(0o640)
        self.engine.install(args())
        self.assertNotEqual(target.read_bytes(), b"user original")
        self.engine.restore()
        self.assertEqual(target.read_bytes(), b"user original")
        self.assertEqual(target.stat().st_mode & 0o777, 0o640)

    def test_repeat_install_preserves_first_backup(self):
        self.engine.install(args())
        first = self.engine.load_state()
        self.engine.install(args())
        repeated = self.engine.load_state()
        self.assertEqual(first["files"], repeated["files"])
        self.assertEqual(first["settings"], repeated["settings"])
        self.engine.restore()
        self.assertEqual(self.settings.values, self.settings.initial)

    def test_profile_switch_restores_original_baseline(self):
        self.engine.install(args())
        self.engine.install(args("signal", gtk3=True))
        self.assertEqual(self.settings.get("org.gnome.desktop.interface", "icon-theme"), "'TBA-Signal'")
        self.assertTrue((self.paths.data / "icons/TBA-Redline/index.theme").is_file())
        self.assertTrue((self.paths.data / "icons/TBA-Signal/index.theme").is_file())
        self.engine.restore()
        self.assertEqual(self.settings.values, self.settings.initial)
        self.assertFalse((self.paths.data / "icons/TBA-Redline").exists())
        self.assertFalse((self.paths.data / "icons/TBA-Signal").exists())

    def test_restore_preserves_later_file_edit(self):
        self.engine.install(args())
        target = self.paths.data / "icons/TBA-Redline/index.theme"
        target.write_bytes(b"my later edit")
        result = self.engine.restore()
        self.assertTrue(result["conflicts"])
        self.assertEqual(target.read_bytes(), b"my later edit")
        self.assertIn(str(target), self.engine.load_state()["files"])

    def test_restore_preserves_later_setting_edit(self):
        self.engine.install(args())
        self.settings.values["org.gnome.desktop.interface", "icon-theme"] = "'MyOwnTheme'"
        result = self.engine.restore()
        self.assertTrue(result["conflicts"])
        self.assertEqual(self.settings.get("org.gnome.desktop.interface", "icon-theme"), "'MyOwnTheme'")

    def test_restore_keeps_assets_referenced_by_changed_wallpaper(self):
        self.engine.install(args())
        selected = self.paths.payload / "wallpapers/signal.png"
        self.settings.values["org.gnome.desktop.background", "picture-uri"] = tba.variant_string(selected.as_uri())
        result = self.engine.restore()
        self.assertTrue(result["conflicts"])
        self.assertTrue(selected.is_file())
        self.assertGreater(len(self.engine.load_state()["files"]), 0)

    def test_cleanup_failure_does_not_misreport_commit_as_rollback(self):
        original_rmtree = tba.shutil.rmtree

        def failed_cleanup(path, *a, **kw):
            if Path(path).name.startswith("transaction-"):
                raise PermissionError("injected cleanup failure")
            return original_rmtree(path, *a, **kw)

        with mock.patch.object(tba.shutil, "rmtree", side_effect=failed_cleanup):
            result = self.engine.install(args())
        self.assertEqual(self.engine.load_state()["status"], "installed")
        self.assertFalse(self.paths.journal.exists())
        self.assertTrue(any("Committed successfully" in x for x in result["messages"]))

    def test_parallel_mutations_are_locked(self):
        with tba.state_lock(self.paths):
            with self.assertRaisesRegex(tba.DesktopError, "Another TBA operation"):
                with tba.state_lock(self.paths):
                    pass

    def test_install_refuses_overwrite_of_later_edit(self):
        self.engine.install(args())
        target = self.paths.payload / "wallpapers/redline.png"
        target.write_bytes(b"user edit")
        before = dict(self.settings.values)
        with self.assertRaisesRegex(tba.DesktopError, "later edits"):
            self.engine.install(args("signal"))
        self.assertEqual(target.read_bytes(), b"user edit")
        self.assertEqual(self.settings.values, before)

    def test_destination_symlink_is_refused_without_target_writes(self):
        outside = self.base / "outside"
        outside.mkdir()
        self.paths.data.mkdir()
        (self.paths.data / "icons").symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(tba.DesktopError, "symbolic-link"):
            self.engine.install(args())
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse(self.paths.ledger.exists())

    def test_package_symlink_is_refused(self):
        (self.root / "wallpapers/linked.png").symlink_to(self.base / "outside.png")
        self.write_manifest()
        with self.assertRaisesRegex(tba.DesktopError, "symbolic.link"):
            self.engine.install(args())
        self.assertFalse(self.paths.data.exists())

    def test_failure_rolls_back_files_and_settings(self):
        target = self.paths.data / "icons/TBA-Redline/index.theme"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"before")
        self.settings.fail_key = "icon-theme"
        self.settings.fail_once = True
        with self.assertRaisesRegex(tba.DesktopError, "rolled back"):
            self.engine.install(args())
        self.assertEqual(target.read_bytes(), b"before")
        self.assertEqual(self.settings.values, self.settings.initial)
        self.assertFalse(self.paths.payload.exists())
        self.assertFalse(self.paths.journal.exists())
        self.assertFalse(self.paths.ledger.exists())

    def test_interrupted_transaction_recovers(self):
        self.paths.data.mkdir()
        target = self.paths.data / "example.txt"
        target.write_bytes(b"before")
        tx = tba.Transaction(self.paths, self.settings)
        tx.file(target, b"after")
        tx.setting("org.gnome.desktop.interface", "color-scheme", "'prefer-dark'")
        self.assertTrue(self.paths.journal.exists())
        with self.assertRaisesRegex(tba.DesktopError, "interrupted"):
            self.engine.load_state()
        conflicts = tba.recover_transaction(self.paths, self.settings)
        self.assertEqual(conflicts, [])
        self.assertEqual(target.read_bytes(), b"before")
        self.assertEqual(self.settings.values, self.settings.initial)
        self.assertFalse(self.paths.journal.exists())

    def test_recovery_preserves_edits_after_interruption(self):
        self.paths.data.mkdir()
        target = self.paths.data / "example.txt"
        target.write_bytes(b"before")
        tx = tba.Transaction(self.paths, self.settings)
        tx.file(target, b"after")
        target.write_bytes(b"later human edit")
        conflicts = tba.recover_transaction(self.paths, self.settings)
        self.assertTrue(conflicts)
        self.assertEqual(target.read_bytes(), b"later human edit")
        self.assertTrue(self.paths.journal.exists())

    def test_shell_requires_existing_enabled_extension(self):
        with self.assertRaisesRegex(tba.DesktopError, "already-installed and enabled"):
            self.engine.install(args(shell=True))
        self.assertFalse(self.paths.data.exists())
        self.settings.extension_enabled = True
        self.engine.install(args(shell=True))
        self.assertEqual(self.settings.get("org.gnome.shell.extensions.user-theme", "name"), "'TBA-Redline'")

    def test_locked_key_fails_before_any_writes(self):
        self.settings.locked.add(("org.gnome.desktop.interface", "icon-theme"))
        with self.assertRaisesRegex(tba.DesktopError, "locked by policy"):
            self.engine.install(args())
        self.assertFalse(self.paths.data.exists())

    def test_restore_dry_run_leaves_installed_state_unchanged(self):
        self.engine.install(args())
        ledger = self.paths.ledger.read_bytes()
        values = dict(self.settings.values)
        result = self.engine.restore(dry_run=True)
        self.assertGreater(result["files_to_restore"], 0)
        self.assertEqual(ledger, self.paths.ledger.read_bytes())
        self.assertEqual(values, self.settings.values)

    def test_missing_optional_schema_is_skipped(self):
        del self.settings.values["org.gnome.desktop.background", "picture-uri-dark"]
        result = self.engine.install(args())
        self.assertTrue(any("picture-uri-dark" in x for x in result["messages"]))

    def test_backup_corruption_preserves_installed_file(self):
        target = self.paths.data / "icons/TBA-Redline/index.theme"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"original")
        self.engine.install(args())
        record = self.engine.load_state()["files"][str(target)]
        Path(record["original"]["backup"]).write_bytes(b"corrupt")
        installed = target.read_bytes()
        result = self.engine.restore()
        self.assertTrue(result["conflicts"])
        self.assertEqual(target.read_bytes(), installed)

    def test_equivalent_gvariant_forms_are_recognized(self):
        self.assertTrue(tba.variants_equal("@as []", "[]"))
        self.assertTrue(tba.variants_equal("['red', 'green']", '["red","green"]'))
        self.assertTrue(tba.variants_equal("'TBA'", '"TBA"'))
        self.assertFalse(tba.variants_equal("false", "true"))

    def test_path_traversal_in_state_destination_is_refused(self):
        outside = self.paths.data / ".." / "outside.txt"
        with self.assertRaisesRegex(tba.DesktopError, "outside the user data"):
            self.paths.allowed(outside)

    def test_relative_xdg_directory_is_refused(self):
        with self.assertRaisesRegex(tba.DesktopError, "absolute paths"):
            tba.Paths(Path("relative-data"), self.base / "state")

    def test_terminal_profile_round_trip_preserves_existing_profiles(self):
        config = {"name": "TBA Redline", "foreground": "#E5E7EB", "background": "#050608", "cursor": "#FF1744", "palette": ["#121317"] * 16}
        self.write("terminal/gnome-terminal-redline.json", json.dumps(config).encode())
        ident = str(tba.uuid.uuid5(tba.uuid.NAMESPACE_URL, "https://the-black-agency.invalid/terminal/redline"))
        schema = f"org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:{ident}/"
        self.settings.values.update({
            ("org.gnome.Terminal.ProfilesList", "list"): "['existing-profile']",
            ("org.gnome.Terminal.ProfilesList", "default"): "'existing-profile'",
            (schema, "visible-name"): "'Unnamed'",
            (schema, "use-theme-colors"): "true",
            (schema, "foreground-color"): "'#000000'",
            (schema, "background-color"): "'#ffffff'",
            (schema, "palette"): "@as []",
            (schema, "cursor-colors-set"): "false",
            (schema, "cursor-background-color"): "'#000000'",
        })
        before = dict(self.settings.values)
        self.engine.install(args(terminal=True))
        self.assertEqual(tba.parse_list(self.settings.get("org.gnome.Terminal.ProfilesList", "list")), ["existing-profile", ident])
        self.assertEqual(self.settings.get("org.gnome.Terminal.ProfilesList", "default"), tba.variant_string(ident))
        self.engine.restore()
        self.assertEqual(self.settings.values, before)

    def test_doctor_does_not_confirm_xfce_as_gnome(self):
        with mock.patch.object(tba, "os_release", return_value={"ID": "zorin", "VERSION_ID": "17.3", "PRETTY_NAME": "Zorin OS 17.3"}), mock.patch.dict(tba.os.environ, {"XDG_CURRENT_DESKTOP": "XFCE"}):
            result = tba.doctor(self.engine)
        self.assertTrue(result["supported_os_base"])
        self.assertFalse(result["supported_gnome_desktop"])
        self.assertFalse(result["target_detected"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
