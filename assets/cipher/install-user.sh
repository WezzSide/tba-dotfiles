#!/usr/bin/env bash
# TBA // CIPHER: user-level preview of the desktop theme. No sudo, no system files, fully reversible.
#   install-user.sh [redline|signal|blackout|void-black] [--icons] [--dry-run]
#   install-user.sh --revert      put back every setting exactly as it was before the first apply
#   install-user.sh --status
# Copies generated/themes/<theme> to ~/.local/share/themes and the palette's wallpapers to
# ~/.local/share/backgrounds/tba-cipher, then sets the GTK theme, the shell theme (User Themes) and the
# desktop + lock wallpaper. Icons and cursor stay as they are unless --icons is given.
# The first apply saves the old values to ~/.local/state/tba-cipher/backup.tsv; later applies keep that file,
# so --revert always returns to the pre-Cipher state. Boot, GRUB, Plymouth and the login screen are not touched.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd -P)
DIST=$HERE/generated
STATE=${XDG_STATE_HOME:-$HOME/.local/state}/tba-cipher
BACKUP=$STATE/backup.tsv
THEMES=$HOME/.local/share/themes
WALLS=$HOME/.local/share/backgrounds/tba-cipher
declare -A NAMES=([redline]=TBA-Cipher [signal]=TBA-Cipher-Signal [blackout]=TBA-Cipher-Blackout [void-black]=TBA-Cipher-Void-Black [purple]=TBA-Cipher-Purple)
declare -A ICONS=([redline]=TBA-Redline [signal]=TBA-Signal [blackout]=TBA-Blackout [void-black]=TBA-Void-Black [purple]=TBA-Void-Black)
KEYS=(
    "org.gnome.desktop.interface gtk-theme"
    "org.gnome.desktop.interface icon-theme"
    "org.gnome.desktop.interface cursor-theme"
    "org.gnome.shell.extensions.user-theme name"
    "org.gnome.desktop.background picture-uri"
    "org.gnome.desktop.background picture-uri-dark"
    "org.gnome.desktop.background picture-options"
    "org.gnome.desktop.screensaver picture-uri"
)

say() { printf '[tba-cipher] %s\n' "$*"; }
[[ $EUID -ne 0 ]] || { echo "run as your desktop user, not root" >&2; exit 1; }

palette=purple dry=0 icons=0 mode=apply
for a in "$@"; do
    case $a in
        --dry-run) dry=1 ;;
        --icons) icons=1 ;;
        --revert) mode=revert ;;
        --status) mode=status ;;
        redline|signal|blackout|void-black|purple) palette=$a ;;
        *) echo "unknown argument: $a" >&2; exit 2 ;;
    esac
done

run() { if [[ $dry == 1 ]]; then say "would: $*"; else "$@"; fi; }
gset() { run gsettings set "$1" "$2" "$3"; }

case $mode in
status)
    for k in "${KEYS[@]}"; do read -r s key <<<"$k"; printf '%-45s %s\n' "$s $key" "$(gsettings get "$s" "$key" 2>/dev/null || echo '(missing)')"; done
    [[ -f $BACKUP ]] && say "backup: $BACKUP (revert with --revert)" || say "no backup: Cipher was never applied"
    exit 0 ;;
revert)
    [[ -f $BACKUP ]] || { say "nothing to revert ($BACKUP missing)"; exit 0; }
    while IFS=$'\t' read -r s key val; do
        [[ -n $s ]] || continue
        gset "$s" "$key" "$val"
    done <"$BACKUP"
    [[ $dry == 1 ]] || mv "$BACKUP" "$BACKUP.reverted-$(date +%Y%m%d-%H%M%S)"
    say "reverted to the settings from before Cipher (theme files stay in $THEMES; remove TBA-Cipher* there if you like)"
    exit 0 ;;
esac

name=${NAMES[$palette]}
[[ -d $DIST/themes/$name ]] || { echo "missing $DIST/themes/$name: run python3 $HERE/build.py" >&2; exit 1; }
if ! gsettings list-keys org.gnome.shell.extensions.user-theme >/dev/null 2>&1; then
    say "User Themes extension schema not found: the shell theme will not apply (GTK and wallpaper still will)"
fi

if [[ ! -f $BACKUP ]]; then
    run mkdir -p "$STATE"
    if [[ $dry == 0 ]]; then
        for k in "${KEYS[@]}"; do
            read -r s key <<<"$k"
            v=$(gsettings get "$s" "$key" 2>/dev/null) || continue
            printf '%s\t%s\t%s\n' "$s" "$key" "$v"
        done >"$BACKUP"
        say "saved current settings to $BACKUP"
    else
        say "would: save current settings to $BACKUP"
    fi
fi

run mkdir -p "$THEMES" "$WALLS"
run rm -rf "${THEMES:?}/$name"
run cp -r "$DIST/themes/$name" "$THEMES/$name"
run cp "$DIST"/wallpapers/cipher-"$palette"-*.png "$WALLS/"

wall=$WALLS/cipher-$palette-4k.png
lock=$WALLS/cipher-$palette-lock-4k.png
gset org.gnome.desktop.interface gtk-theme "$name"
gsettings list-keys org.gnome.shell.extensions.user-theme >/dev/null 2>&1 && gset org.gnome.shell.extensions.user-theme name "$name"
gset org.gnome.desktop.background picture-uri "file://$wall"
gset org.gnome.desktop.background picture-uri-dark "file://$wall"
gset org.gnome.desktop.background picture-options zoom
gset org.gnome.desktop.screensaver picture-uri "file://$lock"
if [[ $icons == 1 ]]; then
    gset org.gnome.desktop.interface icon-theme "${ICONS[$palette]}"
    gset org.gnome.desktop.interface cursor-theme "${ICONS[$palette]}"
fi
if systemctl --user is-active --quiet 'tba-wallpaper*.timer' 2>/dev/null; then
    say "note: the TBA wallpaper day-cycle timer is active and will replace the wallpaper; stop it with: tba wallpaper static"
fi
say "applied $name ($palette). Revert: $0 --revert"
