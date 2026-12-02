"""Protect compatibility with Zorin 17.3 Appearance's applications filter."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[2] / "desktop/source/build_design_assets.py"
SPEC = spec_from_file_location("build_design_assets", SOURCE)
ASSETS = module_from_spec(SPEC)
SPEC.loader.exec_module(ASSETS)


class AppearanceAssetsTests(unittest.TestCase):
    def test_every_application_theme_has_both_gtk_versions_required_by_zorin(self):
        with tempfile.TemporaryDirectory() as tmp:
            original_root = ASSETS.ROOT
            try:
                ASSETS.ROOT = Path(tmp)
                ASSETS.build_themes()
            finally:
                ASSETS.ROOT = original_root
            for name in ("TBA-Void-Black", "TBA-Redline", "TBA-Signal", "TBA-Blackout"):
                with self.subTest(theme=name):
                    theme = Path(tmp) / "themes" / name
                    self.assertTrue((theme / "gtk-3.0/gtk.css").is_file())
                    self.assertTrue((theme / "gtk-2.0/gtkrc").is_file())
