#!/usr/bin/env bash
# TBA // CIPHER: user-level preview of the desktop theme. No sudo, no system files, fully reversible.
#   install-user.sh [purple|redline|signal|blackout|void-black] [--icons] [--layout|--no-layout] [--terminal|--no-terminal] [--dry-run]
#   install-user.sh --revert      put back every setting exactly as it was before the first apply
#   install-user.sh --status
# Copies generated/themes/<theme> to ~/.local/share/themes and the palette's wallpapers to
# ~/.local/share/backgrounds/tba-cipher, then sets the GTK theme, the shell theme (User Themes) and the
# desktop + lock wallpaper. Icons and cursor stay as they are unless --icons is given.
# --layout (default for purple) sets the 1.4 "Console" layout: GNOME's full-width top bar with the Zorin menu,
# no Zorin dash (dock) and no Zorin taskbar.
# Every palette sets the UI font to Inter and copies the Chakra Petch weights the theme asks for (400 to 700)
# to ~/.local/share/fonts/tba-cipher, so no weight is faked.
# --terminal (default for purple) installs the palette's kitty colours (~/.config/kitty/tba-colors.conf) and the
# two-line Starship prompt (~/.config/starship.toml). The files they replace (symlinks too) are moved to
# ~/.local/state/tba-cipher/files/ once and moved back by --revert.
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
    "org.gnome.desktop.interface font-name"
    "org.gnome.shell enabled-extensions"
    "org.gnome.shell disabled-extensions"
)

say() { printf '[tba-cipher] %s\n' "$*"; }
[[ $EUID -ne 0 ]] || { echo "run as your desktop user, not root" >&2; exit 1; }

palette=purple dry=0 icons=0 mode=apply layout='' terminal=''
for a in "$@"; do
    case $a in
        --dry-run) dry=1 ;;
        --icons) icons=1 ;;
        --layout) layout=1 ;;
        --no-layout) layout=0 ;;
        --terminal) terminal=1 ;;
        --no-terminal) terminal=0 ;;
        --revert) mode=revert ;;
        --status) mode=status ;;
        redline|signal|blackout|void-black|purple) palette=$a ;;
        *) echo "unknown argument: $a" >&2; exit 2 ;;
    esac
done

run() { if [[ $dry == 1 ]]; then say "would: $*"; else "$@"; fi; }
FILES=$STATE/files
# swap_in SRC DEST: keep the original DEST (file or symlink) once in $FILES, then copy SRC over it
swap_in() {
    local src=$1 dest=$2 keep
    keep=$FILES/$(basename "$2")
    run mkdir -p "$FILES" "$(dirname "$dest")"
    if [[ ! -e $keep && ! -L $keep ]]; then
        if [[ -e $dest || -L $dest ]]; then run mv "$dest" "$keep"; else [[ $dry == 1 ]] || : >"$keep.absent"; fi
    fi
    run rm -f "$dest"
    run cp "$src" "$dest"
}
restore_files() {
    local dest keep
    for dest in "$HOME/.config/kitty/tba-colors.conf" "$HOME/.config/starship.toml"; do
        keep=$FILES/$(basename "$dest")
        if [[ -e $keep || -L $keep ]]; then run rm -f "$dest"; run mv "$keep" "$dest"
        elif [[ -e $keep.absent ]]; then run rm -f "$dest" "$keep.absent"; fi
    done
}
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
    restore_files
    [[ $dry == 1 ]] || mv "$BACKUP" "$BACKUP.reverted-$(date +%Y%m%d-%H%M%S)"
    say "reverted to the settings from before Cipher (theme files stay in $THEMES; remove TBA-Cipher* there if you like)"
    exit 0 ;;
esac

name=${NAMES[$palette]}
[[ -d $DIST/themes/$name ]] || { echo "missing $DIST/themes/$name: run python3 $HERE/build.py" >&2; exit 1; }
if ! gsettings list-keys org.gnome.shell.extensions.user-theme >/dev/null 2>&1; then
    say "User Themes extension schema not found: the shell theme will not apply (GTK and wallpaper still will)"
fi

# Save each key's pre-Cipher value once. Keys added in a later version (font, layout) are appended to an
# existing backup the first time they are about to change, so --revert still restores them.
run mkdir -p "$STATE"
added=0
for k in "${KEYS[@]}"; do
    read -r s key <<<"$k"
    [[ -f $BACKUP ]] && grep -q "^$s"$'\t'"$key"$'\t' "$BACKUP" && continue
    v=$(gsettings get "$s" "$key" 2>/dev/null) || continue
    if [[ $dry == 0 ]]; then printf '%s\t%s\t%s\n' "$s" "$key" "$v" >>"$BACKUP"; fi
    added=$((added + 1))
done
(( added == 0 )) || say "$([[ $dry == 1 ]] && echo 'would save' || echo saved) $added current setting(s) to $BACKUP"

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
# Fonts: the repo keeps them in assets/fonts, the tba-os-desktop package next to this script
for fonts in "$HERE/fonts/chakra-petch" "$HERE/../fonts/chakra-petch"; do
    [[ -d $fonts ]] || continue
    run mkdir -p "$HOME/.local/share/fonts/tba-cipher"
    run cp "$fonts"/ChakraPetch-*.ttf "$HOME/.local/share/fonts/tba-cipher/"
    command -v fc-cache >/dev/null && run fc-cache -f "$HOME/.local/share/fonts/tba-cipher"
    break
done
if grep -qix 'Inter' < <(fc-list : family 2>/dev/null); then gset org.gnome.desktop.interface font-name 'Inter 11'
else say "Inter font not installed (apt install fonts-inter): UI font left as it is"; fi
fc-list : family 2>/dev/null | grep -qi '^Iosevka Nerd Font Mono' || say "Iosevka Nerd Font Mono not installed (tba tools): clocks fall back to the system mono"
[[ -n $layout ]] || { [[ $palette == purple ]] && layout=1 || layout=0; }
if [[ $layout == 1 ]]; then
    # Console: GNOME's own top bar (Purple CSS makes it 38px) + Zorin menu, no dock and no bottom taskbar.
    # Done with extensions, so it works whichever Zorin layout was active before.
    read -r en dis < <(python3 - "$(gsettings get org.gnome.shell enabled-extensions)" "$(gsettings get org.gnome.shell disabled-extensions)" <<'PY'
import ast, sys
parse = lambda v: ast.literal_eval(v.replace("@as ", ""))
en, dis = parse(sys.argv[1]), parse(sys.argv[2])
off = ["zorin-dash@zorinos.com", "zorin-taskbar@zorinos.com"]
on = ["zorin-menu@zorinos.com", "user-theme@gnome-shell-extensions.gcampax.github.com", "zorin-hide-activities-move-clock@zorinos.com"]
en = [e for e in en if e not in off] + [e for e in on if e not in en]
dis = [d for d in dis if d not in on] + [d for d in off if d not in dis]
fmt = lambda l: "[" + ",".join(repr(x) for x in l) + "]"
print(fmt(en), fmt(dis))
PY
)
    gset org.gnome.shell enabled-extensions "$en"
    gset org.gnome.shell disabled-extensions "$dis"
fi
[[ -n $terminal ]] || { [[ $palette == purple ]] && terminal=1 || terminal=0; }
if [[ $terminal == 1 ]]; then
    swap_in "$DIST/terminal/kitty-$palette.conf" "$HOME/.config/kitty/tba-colors.conf"
    swap_in "$DIST/terminal/starship-$palette.toml" "$HOME/.config/starship.toml"
    say "terminal: kitty colours and two-line prompt for $palette (open a new terminal to see them)"
fi
if systemctl --user is-active --quiet 'tba-wallpaper*.timer' 2>/dev/null; then
    say "note: the TBA wallpaper day-cycle timer is active and will replace the wallpaper; stop it with: tba wallpaper static"
fi
say "applied $name ($palette). Revert: $0 --revert"
