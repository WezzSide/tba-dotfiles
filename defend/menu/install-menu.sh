#!/usr/bin/env bash
# TBA // Defend menu, user level and reversible (1.4).
#   install-menu.sh [--dry-run]     launchers + XDG submenu (Zorin menu) + "TBA // Defend" app-grid folder
#   install-menu.sh --revert        remove exactly what this script added
# Launchers only show for tools that are installed (TryExec). Terminal tools run via ~/.local/bin/tba-defend-run.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd -P)
APPS=$HOME/.local/share/applications
DIRS=$HOME/.local/share/desktop-directories
MENUS=${XDG_CONFIG_HOME:-$HOME/.config}/menus/applications-merged
BIN=$HOME/.local/bin
FOLDERS=org.gnome.desktop.app-folders
FOLDER="org.gnome.desktop.app-folders.folder:/org/gnome/desktop/app-folders/folders/tba-defend/"
say() { printf '[tba-defend] %s\n' "$*"; }
[[ $EUID -ne 0 ]] || { echo "run as your desktop user, not root" >&2; exit 1; }
dry=0 mode=apply
for a in "$@"; do
    case $a in --dry-run) dry=1 ;; --revert) mode=revert ;; *) echo "unknown argument: $a" >&2; exit 2 ;; esac
done
run() { if [[ $dry == 1 ]]; then say "would: $*"; else "$@"; fi; }
have_gs() { command -v gsettings >/dev/null && gsettings list-keys $FOLDERS >/dev/null 2>&1; }
children() {  # print folder-children with tba-defend added (add) or removed (del)
    python3 - "$1" "$(gsettings get $FOLDERS folder-children)" <<'PY'
import ast, sys
op, cur = sys.argv[1], sys.argv[2].replace("@as ", "")
kids = [k for k in ast.literal_eval(cur) if k != "tba-defend"]
if op == "add": kids.append("tba-defend")
print("[" + ", ".join(repr(k) for k in kids) + "]")
PY
}

if [[ $mode == revert ]]; then
    run rm -f "$APPS"/tba-defend-*.desktop "$DIRS"/tba-defend*.directory "$MENUS/tba-defend.menu" "$BIN/tba-defend-run"
    if have_gs; then
        run gsettings set $FOLDERS folder-children "$(children del)"
        run gsettings reset-recursively "$FOLDER"
    fi
    say "TBA // Defend menu removed"; exit 0
fi

run mkdir -p "$APPS" "$DIRS" "$MENUS" "$BIN"
run cp "$HERE"/applications/*.desktop "$APPS/"
run cp "$HERE"/desktop-directories/*.directory "$DIRS/"
run cp "$HERE/menus/tba-defend.menu" "$MENUS/"
run install -m 0755 "$HERE/bin/tba-defend-run" "$BIN/tba-defend-run"
if have_gs; then
    run gsettings set "$FOLDER" name 'TBA // Defend'
    run gsettings set "$FOLDER" categories "['X-TBA-Defend']"
    run gsettings set $FOLDERS folder-children "$(children add)"
fi
command -v update-desktop-database >/dev/null && run update-desktop-database -q "$APPS" || true
n=0; for f in "$HERE"/applications/*.desktop; do t=$(sed -n 's/^TryExec=//p' "$f"); command -v "$t" >/dev/null 2>&1 && n=$((n + 1)); done
say "installed: $n of $(ls "$HERE"/applications/*.desktop | wc -l) tools are present and show in the menu. Revert: $0 --revert"
