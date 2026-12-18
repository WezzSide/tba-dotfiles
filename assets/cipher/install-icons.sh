#!/usr/bin/env bash
# TBA // CIPHER app icons for Obsidian, Terminal, Files, Claude and Codex. User level, reversible.
#   install-icons.sh [redline|signal|blackout|void-black] [--dry-run]
#   install-icons.sh --revert
# Copies generated/icons/<palette>/*.svg to ~/.local/share/icons/tba-cipher/ and points the launchers at them
# with an absolute Icon= path (wins over any icon theme). Existing launchers in ~/.local/share/applications
# are backed up once before their Icon= line changes; system launchers are copied there first (and removed
# again on --revert). Codex gets a new launcher (tba-codex.desktop, runs `codex` in kitty).
# Backups: ~/.local/state/tba-cipher/icons/. Nothing outside your home directory changes.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd -P)
SRC=$HERE/generated/icons
APPS=$HOME/.local/share/applications
ICONS=$HOME/.local/share/icons/tba-cipher
STATE=${XDG_STATE_HOME:-$HOME/.local/state}/tba-cipher/icons
CREATED=$STATE/created.txt
[[ $EUID -ne 0 ]] || { echo "run as your desktop user, not root" >&2; exit 1; }
say() { printf '[tba-cipher icons] %s\n' "$*"; }

# launcher file -> icon; the first existing source wins (user copy, then system locations)
LAUNCHERS=(
    "obsidian_obsidian.desktop obsidian"
    "md.obsidian.Obsidian.desktop obsidian"
    "org.gnome.Terminal.desktop terminal"
    "kitty.desktop terminal"
    "org.gnome.Nautilus.desktop files"
    "org.kde.dolphin.desktop files"
    "com.anthropic.Claude.desktop claude"
)
SYSDIRS=(/usr/share/applications /var/lib/snapd/desktop/applications /var/lib/flatpak/exports/share/applications)

palette=purple dry=0 mode=apply
for a in "$@"; do
    case $a in
        --dry-run) dry=1 ;;
        --revert) mode=revert ;;
        redline|signal|blackout|void-black|purple) palette=$a ;;
        *) echo "unknown argument: $a" >&2; exit 2 ;;
    esac
done
run() { if [[ $dry == 1 ]]; then say "would: $*"; else "$@"; fi; }

if [[ $mode == revert ]]; then
    shopt -s nullglob
    for orig in "$STATE"/*.desktop.orig; do
        f=$(basename "$orig" .orig)
        run cp "$orig" "$APPS/$f" && run rm "$orig"
        say "restored $f"
    done
    if [[ -f $CREATED ]]; then
        while read -r f; do [[ -n $f ]] && run rm -f "$APPS/$f" && say "removed $f"; done <"$CREATED"
        run rm "$CREATED"
    fi
    run rm -f "$STATE"/created-*
    command -v update-desktop-database >/dev/null && run update-desktop-database -q "$APPS" || true
    say "reverted (icon files stay in $ICONS)"
    exit 0
fi

[[ -d $SRC/$palette ]] || { echo "missing $SRC/$palette: run python3 $HERE/icons.py" >&2; exit 1; }
run mkdir -p "$ICONS" "$APPS" "$STATE"
for svg in "$SRC/$palette"/*.svg; do run cp "$svg" "$ICONS/$(basename "$svg")"; done

set_icon() {  # file icon-name
    local f=$1 icon=$ICONS/tba-cipher-$2.svg src=""
    if [[ -f $APPS/$f ]]; then
        [[ -f $STATE/$f.orig || -f $STATE/created-$f ]] || run cp "$APPS/$f" "$STATE/$f.orig"
    else
        local d
        for d in "${SYSDIRS[@]}"; do [[ -f $d/$f ]] && { src=$d/$f; break; }; done
        [[ -n $src ]] || return 0
        run cp "$src" "$APPS/$f"
        if [[ $dry == 0 ]]; then echo "$f" >>"$CREATED"; touch "$STATE/created-$f"; fi
    fi
    run sed -i "s|^Icon=.*|Icon=$icon|" "$APPS/$f"
    say "$f -> tba-cipher-$2"
}
for entry in "${LAUNCHERS[@]}"; do set_icon $entry; done

if [[ ! -f $APPS/tba-codex.desktop ]]; then
    if [[ $dry == 1 ]]; then say "would: create tba-codex.desktop"; else
        cat >"$APPS/tba-codex.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Codex
Comment=OpenAI Codex CLI in kitty (TBA // Cipher launcher)
Exec=kitty --class tba-codex --title Codex bash -ic codex
Icon=$ICONS/tba-cipher-codex.svg
Terminal=false
Categories=Development;
StartupWMClass=tba-codex
EOF
        echo tba-codex.desktop >>"$CREATED"
        say "created tba-codex.desktop"
    fi
else
    run sed -i "s|^Icon=.*|Icon=$ICONS/tba-cipher-codex.svg|" "$APPS/tba-codex.desktop"
fi
command -v update-desktop-database >/dev/null && run update-desktop-database -q "$APPS" || true
say "done ($palette). Revert: $0 --revert"
