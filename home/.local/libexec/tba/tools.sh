#!/usr/bin/env bash
# Installs or updates the TBA // OS tools that do not come from apt: atuin, lazygit, yazi, mise
# (GitHub releases, verified against GitHub's sha256 digest), the Iosevka and JetBrainsMono Nerd Fonts and the
# Astra Monitor extension. Everything lands in ~/.local, so no sudo.
#   tools.sh          install what is missing, update what is outdated
#   tools.sh --check  list installed vs latest versions only
set -euo pipefail

R=$'\e[38;2;255;23;68m' G=$'\e[38;2;67;240;93m' D=$'\e[38;2;139;145;156m' Z=$'\e[0m'
say() { printf '%s›%s %s\n' "$R" "$Z" "$*"; }
ok() { printf '%s✔%s %s\n' "$G" "$Z" "$*"; }

CHECK=0; [[ ${1:-} == --check ]] && CHECK=1
BIN=$HOME/.local/bin
STATE=${XDG_STATE_HOME:-$HOME/.local/state}/tba/tools
mkdir -p "$BIN" "$STATE"
WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT

# name | repo | asset regex | binaries inside the archive
TOOLS=(
    "atuin|atuinsh/atuin|^atuin-x86_64-unknown-linux-gnu\.tar\.gz$|atuin"
    "lazygit|jesseduffield/lazygit|_linux_x86_64\.tar\.gz$|lazygit"
    "yazi|sxyazi/yazi|^yazi-x86_64-unknown-linux-gnu\.zip$|yazi ya"
    "mise|jdx/mise|-linux-x64\.tar\.gz$|mise"
    "nerd-font|ryanoasis/nerd-fonts|^JetBrainsMono\.tar\.xz$|"
    "nerd-font-iosevka|ryanoasis/nerd-fonts|^Iosevka\.tar\.xz$|"
)

latest() { # repo regex -> "tag url sha256"
    curl -fsSL "https://api.github.com/repos/$1/releases/latest" | python3 -c '
import json, re, sys
d = json.load(sys.stdin)
a = next(x for x in d["assets"] if re.search(sys.argv[1], x["name"]))
print(d["tag_name"], a["browser_download_url"], (a.get("digest") or "").removeprefix("sha256:"))' "$2"
}

for entry in "${TOOLS[@]}"; do
    IFS='|' read -r name repo regex bins <<< "$entry"
    have=$(cat "$STATE/$name" 2>/dev/null || echo none)
    read -r tag url sum < <(latest "$repo" "$regex") || { say "$name: could not reach GitHub, skipped"; continue; }
    if [[ $have == "$tag" ]]; then ok "$name $tag ${D}(current)${Z}"; continue; fi
    if ((CHECK)); then say "$name: $have → $tag"; continue; fi
    say "$name: $have → $tag"
    f=$WORK/$(basename "$url"); curl -fsSL -o "$f" "$url"
    if [[ -n $sum ]]; then echo "$sum  $f" | sha256sum -c --quiet
    else say "$name: no checksum published, skipped"; continue; fi
    x=$WORK/$name; mkdir -p "$x"
    case $f in
        *.zip) unzip -q "$f" -d "$x" ;;
        *.tar.xz) tar -xJf "$f" -C "$x" ;;
        *) tar -xzf "$f" -C "$x" ;;
    esac
    if [[ $name == nerd-font ]]; then
        dst=$HOME/.local/share/fonts/JetBrainsMonoNerd; rm -rf "$dst"; mkdir -p "$dst"
        find "$x" -name '*.ttf' -exec cp {} "$dst/" \;
        fc-cache -f "$dst" >/dev/null
    elif [[ $name == nerd-font-iosevka ]]; then
        # the brand mono (terminal, clocks, documents); only the Mono family in four styles, the archive holds 81 files
        dst=$HOME/.local/share/fonts/IosevkaNerd; rm -rf "$dst"; mkdir -p "$dst"
        cp "$x"/IosevkaNerdFontMono-{Regular,Bold,Italic,BoldItalic}.ttf "$dst/"
        fc-cache -f "$dst" >/dev/null
    else
        for b in $bins; do install -m755 "$(find "$x" -type f -name "$b" -perm -u+x | head -1)" "$BIN/$b"; done
    fi
    echo "$tag" > "$STATE/$name"
    ok "$name $tag"
done

# bash-preexec: atuin's bash hook needs it; pinned, it rarely changes
PREEXEC=$HOME/.config/tba/bash-preexec.sh
[[ -s $PREEXEC ]] || { ((CHECK)) || curl -fsSL -o "$PREEXEC" \
    https://raw.githubusercontent.com/rcaloras/bash-preexec/0.6.0/bash-preexec.sh; }

# Astra Monitor (taskbar system monitor), the newest build for this GNOME Shell
uuid=monitor@astraext.github.io
shell=$(gnome-shell --version 2>/dev/null | grep -oE '[0-9]+' | head -1 || true)
if [[ -n $shell ]] && command -v gnome-extensions >/dev/null; then
    info=$(curl -fsSL "https://extensions.gnome.org/extension-info/?uuid=$uuid&shell_version=$shell" || true)
    tag=$(python3 -c 'import json,sys; d=json.loads(sys.argv[1]); print(d["version"], d["download_url"])' "$info" 2>/dev/null || true)
    read -r ver path <<< "$tag"
    have=$(cat "$STATE/astra-monitor" 2>/dev/null || echo none)
    if [[ -z ${ver:-} ]]; then say "astra-monitor: no build for GNOME $shell"
    elif [[ $have == "$ver" ]]; then ok "astra-monitor v$ver ${D}(current)${Z}"
    elif ((CHECK)); then say "astra-monitor: $have → v$ver"
    else
        curl -fsSL -o "$WORK/astra.zip" "https://extensions.gnome.org$path"
        gnome-extensions install --force "$WORK/astra.zip"
        glib-compile-schemas "$HOME/.local/share/gnome-shell/extensions/$uuid/schemas/"
        echo "$ver" > "$STATE/astra-monitor"
        ok "astra-monitor v$ver ${D}(active after the next login)${Z}"
    fi
fi
