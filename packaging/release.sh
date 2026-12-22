#!/usr/bin/env bash
# Builds, checks and publishes a release of the five packages. Run it on the Zorin machine: boot and defaults are
# generated against the running system.
#   packaging/release.sh build      build from the committed source into ~/.local/share/tba-releases/<tag>/
#   packaging/release.sh publish    put that folder on GitHub as a pre-release (needs gh, asks first)
# The version comes from VERSION, the text from docs/release-notes/<tag>.md.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd -P)
VERSION=$(cat "$REPO/VERSION") TAG=v${VERSION/\~/-}
OUT=$HOME/.local/share/tba-releases/$TAG
NOTES=$REPO/docs/release-notes/$TAG.md
PKGS=(tba-zorin-assets tba-zorin-boot tba-zorin-defaults tba-os-desktop tba-zorin-desktop)
die() { echo "release: $*" >&2; exit 1; }

build() {
    [[ -z $(git -C "$REPO" status --porcelain) ]] || die "uncommitted changes; commit or stash them first"
    [[ -f $NOTES ]] || die "missing $NOTES"
    [[ ! -e $OUT ]] || die "$OUT exists already; move it away or raise VERSION"
    command -v inkscape >/dev/null || die "inkscape is missing (sudo apt install inkscape)"
    local ink; ink=$(inkscape --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+' | head -1)
    [[ $(printf '%s\n' 1.4 "$ink" | sort -V | head -1) == 1.4 ]] \
        || echo "release: Inkscape $ink is older than 1.4, the login background can show colour bands" >&2
    python3 -c 'import fontTools' 2>/dev/null || die "fontTools is missing (sudo apt install python3-fonttools)"
    B=$(mktemp -d); trap 'rm -rf "$B"' EXIT
    git -C "$REPO" archive HEAD | tar -x -C "$B"      # ignored and untracked files stay out of the packages
    "$B/packaging/build-assets.sh"
    "$B/packaging/build-deb.sh"
    if docker info >/dev/null 2>&1; then
        "$B/packaging/test-install.sh" | tee "$B/dist/test-install.log"
        [[ $(grep -c '^rc=0$' "$B/dist/test-install.log") == 4 ]] || die "the container install test failed"
    else
        echo "release: docker is not available, container install test skipped" >&2
    fi
    (cd "$B/dist" && sha256sum "${PKGS[@]/%/_${VERSION}_all.deb}" > SHA256SUMS)
    git -C "$REPO" rev-parse HEAD > "$B/dist/COMMIT"
    mkdir -p "$(dirname "$OUT")"; mv "$B/dist" "$OUT"
    echo "built $TAG in $OUT; next: packaging/release.sh publish"
}

publish() {
    [[ -f $OUT/SHA256SUMS ]] || die "nothing built in $OUT; run: packaging/release.sh build"
    [[ $(cat "$OUT/COMMIT") == $(git -C "$REPO" rev-parse HEAD) ]] || die "$OUT was built from another commit"
    (cd "$OUT" && sha256sum -c SHA256SUMS)
    read -rp "Publish $TAG on WezzSide/tba-releases as a pre-release? [y/N] " answer
    [[ $answer == [yY] ]] || die "not published"
    (cd "$OUT" && gh release create "$TAG" --repo WezzSide/tba-releases --target main --prerelease \
        --title "TBA // OS ${VERSION/\~/ } (pre-release)" --notes-file "$NOTES" \
        "${PKGS[@]/%/_${VERSION}_all.deb}" SHA256SUMS)
}

case ${1:-} in
    build | publish) "$1" ;;
    *) sed -n '2,6p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
