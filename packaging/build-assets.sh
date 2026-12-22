#!/usr/bin/env bash
# Builds tba-zorin-assets, tba-zorin-boot, tba-zorin-defaults and the tba-zorin-desktop metapackage into dist/.
# Assets come from assets/collection. Boot and defaults are generated against the running system (its Zorin
# themes, session names and schemas), and defaults also checks the installed tba-zorin-assets, so run this
# on the Zorin release the packages are meant for. Nothing is installed.
#   packaging/build-assets.sh [version]     version defaults to the VERSION file
#   GLIB_COMPILE_RESOURCES=/path/to/glib-compile-resources if libglib2.0-dev-bin is not installed
#   TBA_GREETER=1 to include the opt-in login screen defaults
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd -P)
export TBA_VERSION=${1:-$(cat "$REPO/VERSION")}
export TBA_MAINTAINER=${TBA_MAINTAINER:-THE BLACK AGENCY <wesley@bolk.dev>}
KIT=$REPO/assets/collection/integration/kit-1.1.0
export PYTHONDONTWRITEBYTECODE=1
# Without this PNG the login screen would silently get the old background with the shield (VM finding 3)
[[ -f $REPO/assets/collection/desktop/wallpapers/void-black-login-4k.png ]] || "$REPO/tools/login-background"
B=$(mktemp -d); trap 'rm -rf "$B"' EXIT

python3 "$KIT/build_assets_deb.py" --assets-root "$REPO/assets/collection/desktop" --output-dir "$B/out" >/dev/null
TBA_ASSETS_ROOT="$REPO/assets/collection/desktop" python3 "$KIT/build_boot_deb.py" "$B/out/tba-zorin-boot_${TBA_VERSION}_all.deb" >/dev/null
# TBA_GREETER=1 also sets the cursor and icon theme on the login screen; off unless asked for
python3 "$KIT/build_defaults_deb.py" --image-root / --output-dir "$B/defaults" ${TBA_GREETER:+--greeter} >/dev/null
mv "$B/defaults/tba-zorin-defaults_${TBA_VERSION}_all.deb" "$B/out/"

M=$B/tba-zorin-desktop; mkdir -p "$M/DEBIAN"
cat > "$M/DEBIAN/control" <<CTL
Package: tba-zorin-desktop
Version: $TBA_VERSION
Section: metapackages
Priority: optional
Architecture: all
Maintainer: $TBA_MAINTAINER
Depends: tba-zorin-assets (= $TBA_VERSION), tba-zorin-boot (= $TBA_VERSION), tba-zorin-defaults (= $TBA_VERSION), tba-os-desktop (= $TBA_VERSION)
Description: TBA // OS desktop for Zorin OS (metapackage)
 Installs the artwork, the boot and login presentation, the session defaults
 and the user layer at one version.
CTL
dpkg-deb --root-owner-group -Zxz --build "$M" "$B/out/tba-zorin-desktop_${TBA_VERSION}_all.deb" >/dev/null

mkdir -p "$REPO/dist"
mv "$B/out"/*.deb "$REPO/dist/"
cp "$B/defaults/defaults-build-report.json" "$REPO/dist/tba-zorin-defaults-build-report.json"
ls "$REPO"/dist/tba-zorin-*_"${TBA_VERSION}"_all.deb
