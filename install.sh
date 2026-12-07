#!/usr/bin/env bash
# TBA // OS user layer installer. Links everything under home/ into $HOME, wires up
# bash and git, loads the desktop settings and enables the user units.
# Safe to run again: existing links are left alone, other files are backed up first.
#   ./install.sh          install / repair
#   ./install.sh --check  only show what would change
set -euo pipefail

REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CHECK=0; [[ ${1:-} == --check ]] && CHECK=1
R=$'\e[38;2;255;23;68m' G=$'\e[38;2;67;240;93m' D=$'\e[38;2;139;145;156m' Z=$'\e[0m'

say() { printf '%s›%s %s\n' "$R" "$Z" "$*"; }
ok() { printf '%s✔%s %s\n' "$G" "$Z" "$*"; }
run() { if ((CHECK)); then printf '%s  would: %s%s\n' "$D" "$*" "$Z"; else "$@"; fi; }

# Every link goes through ~/tba-dotfiles, so a moved repo breaks all of them at once.
COMPAT=$HOME/tba-dotfiles REAL=$(readlink -f "$REPO")
if [[ $(readlink -f "$COMPAT" 2>/dev/null) != "$REAL" ]]; then
    say "~/tba-dotfiles does not resolve to $REAL"
    ((CHECK)) && exit 1
    if [[ -e $COMPAT && ! -L $COMPAT ]]; then say "~/tba-dotfiles is a real directory; move it away first"; exit 1; fi
    ln -sfn "$REAL" "$COMPAT"; ok "~/tba-dotfiles repointed"
fi

say "palette (tokens.json)"
if ! "$REPO/tools/tba-tokens" lint -q; then
    ((CHECK)) && exit 1
    say "colour values outside tokens.json are installed as they are; fix them with tools/tba-tokens"
fi

dpkg -s tba-zorin-assets >/dev/null 2>&1 \
    || say "package tba-zorin-assets is not installed; themes, icons and wallpapers will be missing"

# While TBA BLACK VAULT is applied it owns some files and settings: leave those to it.
BV=$(command -v tba-black-vault || true)
[[ -n $BV ]] && "$BV" active || BV=
owned=""
if [[ -n $BV ]]; then owned=$("$BV" owns); say "TBA BLACK VAULT is active: its files, fonts and icon theme are kept"; fi
dconf_without_owned() { if [[ -n $BV ]]; then "$BV" filter-dconf "$1"; else cat; fi; }

say "linking files"
changed=0
while IFS= read -r -d '' src; do
    rel=${src#"$REPO/home/"} dst=$HOME/$rel
    grep -qxF -- "$rel" <<< "$owned" && continue
    [[ -L $dst && $(readlink -f "$dst") == "$(readlink -f "$src")" ]] && continue
    run mkdir -p "$(dirname "$dst")"
    if [[ -e $dst || -L $dst ]]; then
        if cmp -s "$src" "$dst"; then run rm -f "$dst"
        else run mv "$dst" "$dst.voor-tba-dotfiles"; say "backed up ~/$rel"; fi
    fi
    run ln -s "$src" "$dst"; changed=$((changed + 1))
done < <(find "$REPO/home" \( -type f -o -type l \) -print0)
ok "$changed file(s) linked"

say "bash and git"
if ! grep -q 'config/tba/shell.bash' ~/.bashrc 2>/dev/null; then
    ((CHECK)) && echo "  would append the TBA shell layer to ~/.bashrc" || cat >> ~/.bashrc <<'EOF'

# TBA // OS shell layer (banner, tools, colours); must come before starship
[ -f ~/.config/tba/shell.bash ] && . ~/.config/tba/shell.bash
command -v starship >/dev/null && eval "$(starship init bash)"
EOF
fi
git config --global --get-all include.path 2>/dev/null | grep -qx '~/.config/git/tba.gitconfig' \
    || run git config --global --add include.path '~/.config/git/tba.gitconfig'

say "desktop settings"
run dconf load / < <(dconf_without_owned / < "$REPO/dconf/desktop.ini")
P=/org/gnome/terminal/legacy/profiles:
UUID=1c6cc4b5-337a-4598-99c0-0d083e494fba
run dconf load "$P/:$UUID/" < <(dconf_without_owned "$P/:$UUID/" < "$REPO/dconf/terminal-profile.ini")
list=$(dconf read "$P/list" || true)
if [[ $list != *$UUID* ]]; then
    list=${list:-[]}; list=${list%]}; [[ $list == '[' ]] && list="['$UUID']" || list="$list, '$UUID']"
    run dconf write "$P/list" "$list"
fi
run dconf write "$P/default" "'$UUID'"
[[ -r $REPO/dconf/astra-monitor.ini ]] && run dconf load / < "$REPO/dconf/astra-monitor.ini"
ext=$(gsettings get org.gnome.shell enabled-extensions)
[[ $ext == *astraext* ]] || run gsettings set org.gnome.shell enabled-extensions "${ext%]}, 'monitor@astraext.github.io']"

say "tools outside apt (atuin, lazygit, yazi, mise, Nerd Font, Astra Monitor)"
if ((CHECK)); then "$HOME/.local/libexec/tba/tools.sh" --check; else "$HOME/.local/libexec/tba/tools.sh"; fi
run "$HOME/.local/bin/tba" wallpaper day

say "caches and services"
command -v bat >/dev/null && run bat cache --build >/dev/null
command -v fc-cache >/dev/null && run fc-cache -f >/dev/null
run systemctl --user daemon-reload
for unit in "$REPO"/home/.config/systemd/user/*.{path,timer}; do
    if [[ -e $unit ]]; then run systemctl --user enable --now "$(basename "$unit")"; fi
done

if ((CHECK)); then ok "check done, nothing changed"; else ok "TBA // OS user layer is in place"; fi
