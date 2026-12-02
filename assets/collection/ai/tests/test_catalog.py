"""Offline checks against temporary catalog and download fixtures."""
from contextlib import contextmanager
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "tba-ai"
SPEC = spec_from_loader("tba_ai", SourceFileLoader("tba_ai", str(SCRIPT)))
TOOLS = module_from_spec(SPEC)
SPEC.loader.exec_module(TOOLS)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "fixture"
        self.catalog_path = self.root / "options.json"
        self.data = self.root / "components"

    def fixture(self, content, version="1", sha=None, **overrides):
        self.source.write_bytes(content)
        self.catalog_path.write_text(json.dumps([{
            "id": "test-model", "filename": "model.gguf", "ram_mib": 0, "disk_mib": 1,
            "bytes": len(content), "sha256": sha or hashlib.sha256(content).hexdigest(),
            "url": self.source.as_uri(), "version": version,
            "label": "Fixture model", "category": "Model", "license": "Fixture",
            **overrides,
        }]))
        return TOOLS.Catalog(self.catalog_path, self.data)

    def test_install_update_remove(self):
        catalog = self.fixture(b"first version")
        catalog.change("install", "test-model")
        installed = self.data / "test-model/model.gguf"
        self.assertEqual(installed.read_bytes(), b"first version")
        catalog = self.fixture(b"second version", "2")
        catalog.change("update", "test-model")
        self.assertEqual(installed.read_bytes(), b"second version")
        catalog.change("remove", "test-model")
        self.assertFalse(installed.exists())

    def test_bad_checksum_and_unreadable_download_preserve_old_version(self):
        self.fixture(b"original").change("install", "test-model")
        catalog = self.fixture(b"bad", "2", sha="0" * 64)
        with self.assertRaisesRegex(ValueError, "publisher size and SHA-256"):
            catalog.change("update", "test-model")
        self.source.unlink()
        with self.assertRaises(OSError):
            catalog.change("update", "test-model")
        self.assertEqual((self.data / "test-model/model.gguf").read_bytes(), b"original")
        self.assertFalse(list(self.data.glob(".download-*")))

    def test_cancelled_download_preserves_old_version(self):
        self.fixture(b"original").change("install", "test-model")
        catalog = self.fixture(b"new", "2")
        with patch.object(TOOLS, "checked_download", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                catalog.change("update", "test-model")
        self.assertEqual((self.data / "test-model/model.gguf").read_bytes(), b"original")
        self.assertFalse(list(self.data.glob(".download-*")))

    def test_interrupted_activation_restores_previous_before_retry(self):
        self.fixture(b"original").change("install", "test-model")
        (self.data / "test-model").rename(self.data / ".test-model.previous")
        catalog = self.fixture(b"bad", "2", sha="0" * 64)
        with self.assertRaises(ValueError):
            catalog.change("update", "test-model")
        self.assertEqual((self.data / "test-model/model.gguf").read_bytes(), b"original")

    def test_catalog_and_install_share_ram_and_disk_requirements(self):
        catalog = self.fixture(b"model", ram_mib=512)
        entry = catalog.entries["test-model"]
        with patch.object(TOOLS, "available_memory", return_value=256), \
                patch.object(TOOLS.shutil, "disk_usage", return_value=type("Disk", (), {"free": TOOLS.MIB})()):
            result = catalog.eligibility(entry)
            self.assertEqual(result["available_ram_mib"], 256)
            self.assertEqual(result["free_disk_bytes"], TOOLS.MIB)
            self.assertEqual(result["ram_required_mib"], 512)
            self.assertEqual(result["disk_required_bytes"], TOOLS.MIB + len(b"model"))
            self.assertIn("Unavailable", catalog.describe(entry))
            with self.assertRaisesRegex(ValueError, "available RAM"):
                catalog.change("install", "test-model")
        with patch.object(TOOLS, "available_memory", return_value=1024), \
                patch.object(TOOLS.shutil, "disk_usage", return_value=type("Disk", (), {"free": 0})()), \
                patch.object(TOOLS, "checked_download") as download:
            with self.assertRaisesRegex(ValueError, "disk space"):
                catalog.change("install", "test-model")
            download.assert_not_called()
        self.assertFalse(list(self.data.glob(".download-*")))

    def test_missing_apt_dependency_denies_install_but_not_catalog_use(self):
        catalog = self.fixture(b"model", apt="pipx")
        with patch.object(TOOLS.shutil, "which", return_value=None):
            result = catalog.eligibility(catalog.entries["test-model"])
            self.assertIn("pkexec", result["missing_dependencies"])
            with self.assertRaisesRegex(ValueError, "pkexec"):
                catalog.change("install", "test-model")

    def test_cancel_running_http_download_and_retry(self):
        self.fixture(b"original").change("install", "test-model")
        started = threading.Event()
        release = threading.Event()
        body = b"fixture download"

        class Stalled(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body[:1])
                self.wfile.flush()
                started.set()
                release.wait(10)

            def log_message(self, *_):
                pass

        with ThreadingHTTPServer(("127.0.0.1", 0), Stalled) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()

            @contextmanager
            def progress():
                yield started.is_set

            try:
                catalog = self.fixture(body, "2", url=f"http://127.0.0.1:{server.server_port}")
                with patch.object(TOOLS, "stop_process_group", wraps=TOOLS.stop_process_group) as stop:
                    with self.assertRaises(TOOLS.DownloadCancelled):
                        catalog.change("update", "test-model", progress=progress)
                stop.assert_called_once()
                self.assertIsNotNone(stop.call_args.args[0].returncode)
                self.assertTrue(started.is_set())
                self.assertEqual((self.data / "test-model/model.gguf").read_bytes(), b"original")
                self.assertFalse(list(self.data.glob(".download-*")))
            finally:
                release.set()
                server.shutdown()
                thread.join()
        catalog = self.fixture(body, "2")
        catalog.change("update", "test-model")
        self.assertEqual((self.data / "test-model/model.gguf").read_bytes(), body)

    def test_truncated_http_download_preserves_install_and_cleans_stage(self):
        self.fixture(b"original").change("install", "test-model")

        class Interrupted(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Length", "80")
                self.end_headers()
                self.wfile.write(b"truncated")

            def log_message(self, *_):
                pass

        with ThreadingHTTPServer(("127.0.0.1", 0), Interrupted) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                catalog = self.fixture(b"valid version", "2", url=f"http://127.0.0.1:{server.server_port}")
                with self.assertRaisesRegex(ValueError, "Download"):
                    catalog.change("update", "test-model")
            finally:
                server.shutdown()
                thread.join()
        self.assertEqual((self.data / "test-model/model.gguf").read_bytes(), b"original")
        self.assertFalse(list(self.data.glob(".download-*")))

    def test_doctor_reports_installed_versions_without_paths_or_credentials(self):
        catalog = self.fixture(b"model", version="1.2.3")
        catalog.change("install", "test-model")
        catalog = self.fixture(b"new model", version="2.3.4", url="https://redaction.example/?token=secret")
        tool = self.root / "codex"
        tool.touch(mode=0o755)
        output = subprocess.CompletedProcess([], 0, "codex-cli 4.3.2\nwarning: token=secret\n")
        with patch.dict(TOOLS.os.environ, {"OPENAI_API_KEY": "secret"}), \
                patch.object(TOOLS, "SYSTEM_BIN", self.root), \
                patch.object(TOOLS, "run_probe", return_value=output.stdout):
            report = catalog.diagnostics()
        self.assertEqual(report["tools"]["codex"]["installed_version"], "4.3.2")
        self.assertEqual(report["components"][0]["installed_version"], "1.2.3")
        self.assertEqual(report["components"][0]["catalog_version"], "2.3.4")
        exported = json.dumps(report)
        self.assertNotIn("secret", exported)
        self.assertNotIn(str(self.root), exported)
        self.assertNotIn("authenticated", exported)

    def test_version_probe_does_not_inherit_credentials(self):
        with patch.dict(TOOLS.os.environ, {"OPENAI_API_KEY": "private-fixture-value"}):
            result = TOOLS.run_probe(["/bin/sh", "-c", 'printf "%s" "${OPENAI_API_KEY:-absent}"'])
        self.assertEqual(result, "absent")

    def test_export_leaves_existing_file_unchanged(self):
        report = self.root / "diagnostics.txt"
        TOOLS.export_report("fixture report\n", report)
        with self.assertRaises(FileExistsError):
            TOOLS.export_report("another export\n", report)
        self.assertEqual(report.read_text(), "fixture report\n")
        self.assertEqual(report.stat().st_mode & 0o777, 0o600)

    def test_gui_shows_low_ram_as_unavailable_without_an_install_action(self):
        catalog = self.fixture(b"model", ram_mib=512)
        choose = subprocess.CompletedProcess([], 0, "test-model\n")
        quit_dialog = subprocess.CompletedProcess([], 1, "")
        with patch.object(TOOLS, "available_memory", return_value=256), \
                patch.object(TOOLS, "dialog", side_effect=[choose, quit_dialog]) as dialog, \
                patch.object(TOOLS, "view_text") as details:
            TOOLS.gui(catalog, False)
        self.assertIn("Unavailable", dialog.call_args_list[0].args)
        self.assertIn("512 MiB of available RAM", details.call_args.args[0])
