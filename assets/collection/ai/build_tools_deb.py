#!/usr/bin/env python3
"""Build the optional AI catalog's Debian package without installing it."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

SOURCE = Path(__file__).resolve().parent


def build(output, version="1.1.0-1"):
    if output.exists():
        raise ValueError("Choose a new package output")
    subprocess.run(["dpkg", "--validate-version", version], check=True)
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for path in ("DEBIAN", "usr/bin", "usr/share/tba-ai", "usr/share/applications", "etc/xdg/autostart"):
            (root / path).mkdir(parents=True)
        shutil.copyfile(SOURCE / "tba-ai", root / "usr/bin/tba-ai")
        shutil.copyfile(SOURCE / "catalog/options.json", root / "usr/share/tba-ai/options.json")
        (root / "usr/share/applications/tba-ai-tools.desktop").write_text("""[Desktop Entry]
Type=Application
Name=TBA AI Tools
Exec=tba-ai gui
Terminal=false
Icon=utilities-terminal
Categories=Utility;Development;
""")
        (root / "etc/xdg/autostart/tba-ai-welcome.desktop").write_text("""[Desktop Entry]
Type=Application
Name=TBA AI Tools Welcome
Exec=tba-ai welcome
Terminal=false
OnlyShowIn=zorin;
""")
        (root / "DEBIAN/control").write_text(f"""Package: tba-ai-tools
Version: {version}
Architecture: all
Maintainer: THE BLACK AGENCY <tba@localhost>
Depends: python3, zenity, policykit-1
Section: utils
Priority: optional
Description: Explicit user-driven TBA AI Tools catalog
 Local CLI and graphical application for optional components.
""")
        root.chmod(0o755)
        for path in root.rglob("*"):
            if path.is_dir() or path == root / "usr/bin/tba-ai":
                path.chmod(0o755)
            else:
                path.chmod(0o644)
        subprocess.run(["dpkg-deb", "--root-owner-group", "-Zxz", "--build", root, output], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--version", default="1.1.0-1")
    args = parser.parse_args()
    build(args.output, args.version)
