#!/usr/bin/env bash
# TBA // OS preset: Google and Microsoft apps on Zorin OS 18 / Ubuntu 24.04.
# Which apps it installs is set in google-microsoft.conf (1 = install, 0 = skip). Run it as your
# own user: it asks for sudo for the apt and snap parts, and writes the web app launchers to ~/.local.
# Safe to run again: what is already installed is left alone, repo files are only rewritten when they differ.
#   ./google-microsoft.sh                       install everything switched on in the conf
#   ./google-microsoft.sh --check               only show what would change
#   ./google-microsoft.sh --list                show every app and whether it is on
#   ./google-microsoft.sh --only chrome,vscode  just these (ignores the conf)
#   ./google-microsoft.sh --with flutter --without gcloud
#   ./google-microsoft.sh --conf FILE           use another conf file
set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
R=$'\e[38;2;255;23;68m' G=$'\e[38;2;67;240;93m' D=$'\e[38;2;139;145;156m' Z=$'\e[0m'
say() { printf '%s›%s %s\n' "$R" "$Z" "$*"; }
ok() { printf '%s✔%s %s\n' "$G" "$Z" "$*"; }
dim() { printf '%s  %s%s\n' "$D" "$*" "$Z"; }
die() { say "$*"; exit 1; }

# id | group | what
APPS=(
    "chrome|google|Google Chrome"
    "google-pwas|google|Google web apps (Chrome app windows)"
    "gdrive|google|rclone for Google Drive"
    "gcloud|google|Google Cloud CLI"
    "android-studio|google|Android Studio (snap)"
    "flutter|google|Flutter SDK (snap)"
    "earth|google|Google Earth Pro"
    "edge|microsoft|Microsoft Edge"
    "vscode|microsoft|Visual Studio Code"
    "office-pwas|microsoft|Microsoft 365 web apps (Edge app windows)"
    "teams-for-linux|microsoft|teams-for-linux (unofficial client)"
    "onedrive|microsoft|OneDrive client"
    "powershell|microsoft|PowerShell"
    "dotnet|microsoft|.NET SDK 8"
    "azure-cli|microsoft|Azure CLI"
    "rdp|microsoft|Remmina + FreeRDP (Remote Desktop)"
    "mssql-tools|microsoft|SQL Server tools (sqlcmd, bcp)"
    "sqlserver|microsoft|SQL Server 2025"
    "intune|microsoft|Intune Company Portal (managed devices)"
    "defender|microsoft|Defender for Endpoint (managed devices)"
)

# ── arguments and conf ──────────────────────────────────────────────────────────
CHECK=0 LIST=0 ONLY="" WITH="" WITHOUT=""
CONF=${XDG_CONFIG_HOME:-$HOME/.config}/tba/google-microsoft.conf
[[ -r $CONF ]] || CONF=$HERE/google-microsoft.conf
while (($#)); do
    case $1 in
        --check) CHECK=1 ;;
        --list) LIST=1 ;;
        --only) ONLY=${2:?--only needs a list}; shift ;;
        --with) WITH+=",${2:?--with needs a list}"; shift ;;
        --without) WITHOUT+=",${2:?--without needs a list}"; shift ;;
        --conf) CONF=${2:?--conf needs a file}; shift ;;
        -h|--help) sed -n '2,13p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) die "unknown option $1 (see --help)" ;;
    esac
    shift
done

declare -A ON=()
ONEDRIVE_CLIENT=rclone
[[ -r $CONF ]] || die "conf not found: $CONF"
while IFS= read -r line; do
    line=${line%%#*}; line=${line//[[:space:]]/}
    [[ $line == *=* ]] || continue
    key=${line%%=*} val=${line#*=}
    if [[ $key == onedrive_client ]]; then ONEDRIVE_CLIENT=$val; else ON[$key]=$val; fi
done < "$CONF"

known() { local a; for a in "${APPS[@]}"; do [[ ${a%%|*} == "$1" ]] && return 0; done; return 1; }
set_list() { # "a,b,c" value
    local id; IFS=',' read -ra ids <<< "$1"
    for id in "${ids[@]}"; do
        [[ -z $id ]] && continue
        known "$id" || die "unknown app '$id' (see --list)"
        ON[$id]=$2
    done
}
if [[ -n $ONLY ]]; then for a in "${APPS[@]}"; do ON[${a%%|*}]=0; done; set_list "$ONLY" 1; fi
set_list "$WITH" 1
set_list "$WITHOUT" 0
[[ $ONEDRIVE_CLIENT == rclone || $ONEDRIVE_CLIENT == abraunegg ]] \
    || die "onedrive_client must be rclone or abraunegg, not '$ONEDRIVE_CLIENT'"

if ((LIST)); then
    for a in "${APPS[@]}"; do
        IFS='|' read -r id group what <<< "$a"
        if [[ ${ON[$id]:-0} == 1 ]]; then mark="${G}on ${Z}"; else mark="${D}off${Z}"; fi
        printf '  %s  %-10s %-16s %s%s%s\n' "$mark" "$group" "$id" "$D" "$what" "$Z"
    done
    dim "conf: $CONF"
    exit 0
fi

# ── system checks ───────────────────────────────────────────────────────────────
((EUID)) || die "run this as your own user, not root: the web app launchers go to your home"
[[ $(dpkg --print-architecture) == amd64 ]] || die "only amd64 is supported (most of these apps ship amd64 only)"
# shellcheck source=/dev/null
. /etc/os-release
CODENAME=${UBUNTU_CODENAME:-${VERSION_CODENAME:-}}
case $CODENAME in
    noble) UBU=24.04 ;;
    jammy) UBU=22.04 ;;
    *) die "Ubuntu base '$CODENAME' is not supported (Zorin OS 17/18 = jammy/noble)" ;;
esac

APPS_DIR=$HOME/.local/share/applications
ICON_DIR=$HOME/.local/share/icons/tba-pwa
WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT
# Each app runs in a subshell (so 'set -e' stops just that app); state crosses over as files.
dirty() { : > "$WORK/apt-dirty"; }
changed() { echo >> "$WORK/changes"; }
changes() { [[ -e $WORK/changes ]] && wc -l < "$WORK/changes" || echo 0; }

sudo_() { if ((CHECK)); then printf '%s  would: sudo %s%s\n' "$D" "$*" "$Z"; else sudo "$@"; fi; }
have_pkg() { [[ $(dpkg-query -W -f='${Status}' "$1" 2>/dev/null) == 'install ok installed' ]]; }
has_remote() { grep -qE ":[[:space:]]+$1\$" <<< "$(rclone listremotes --long 2>/dev/null)"; }
have_snap() { command -v snap >/dev/null && snap list "$1" >/dev/null 2>&1; }

# Writes a root-owned file only when its content changes; marks apt for an update.
put_root() { # path content
    if [[ -r $1 ]] && [[ $(cat "$1") == "$2" ]]; then return 0; fi
    if ((CHECK)); then dim "would write $1"; else printf '%s\n' "$2" | sudo tee "$1" >/dev/null; fi
    dirty
}
key() { # url keyring
    [[ -s $2 ]] && return 0
    if ((CHECK)); then dim "would add signing key $2"; return 0; fi
    curl -fsSL "$1" | gpg --dearmor | sudo tee "$2" >/dev/null
    dirty
}
apt_get() { # packages...: installs the ones that are missing
    local missing=() p
    for p in "$@"; do have_pkg "$p" || missing+=("$p"); done
    ((${#missing[@]})) || return 0
    if [[ -e $WORK/apt-dirty ]]; then sudo_ apt-get update -qq; rm -f "$WORK/apt-dirty"; fi
    sudo_ env DEBIAN_FRONTEND=noninteractive ${ACCEPT_EULA:+ACCEPT_EULA=$ACCEPT_EULA} apt-get install -y -qq "${missing[@]}"
    changed
}
deb_url() { # url: download a .deb and let apt install it (and its dependencies)
    if ((CHECK)); then dim "would download and install $1"; changed; return 0; fi
    local f; f=$WORK/$(basename "${1%%\?*}")
    curl -fsSL -o "$f" "$1"
    sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "$f"
    changed
}
snap_get() { # name [--classic]
    have_snap "$1" && return 0
    command -v snap >/dev/null || { say "$1: snapd is not installed, skipped (sudo apt install snapd)"; return 0; }
    sudo_ snap install "$@"
    changed
}

MS_KEY=/usr/share/keyrings/microsoft.gpg
ms_key() { key https://packages.microsoft.com/keys/microsoft.asc "$MS_KEY"; }
# packages.microsoft.com/ubuntu/<ver>/prod: PowerShell, mssql-tools18, Intune, Defender.
ms_prod() {
    have_pkg packages-microsoft-prod && return 0
    deb_url "https://packages.microsoft.com/config/ubuntu/$UBU/packages-microsoft-prod.deb"
    dirty
    # That repo also carries .NET builds that clash with Ubuntu's own; keep .NET on the Ubuntu archive.
    put_root /etc/apt/preferences.d/tba-dotnet-ubuntu "Package: dotnet* aspnet* netstandard*
Pin: origin \"packages.microsoft.com\"
Pin-Priority: -10"
}

# Web app launchers: a .desktop file per app that opens the site in its own browser window.
pwa() { # browser id name url
    local browser=$1 id=$2 name=$3 url=$4 host icon file
    host=${url#https://}; host=${host%%/*}
    file=$APPS_DIR/tba-pwa-$id.desktop
    icon=$ICON_DIR/$id.png
    if [[ ! -s $icon ]] && ((!CHECK)); then
        mkdir -p "$ICON_DIR"
        curl -fsSL -o "$icon" "https://www.google.com/s2/favicons?domain=$host&sz=128" 2>/dev/null || rm -f "$icon"
    fi
    [[ -s $icon ]] || icon=$browser
    local body="[Desktop Entry]
Type=Application
Name=$name
Comment=$name web app (TBA // OS preset)
Exec=$browser --app=$url
Icon=$icon
Categories=Network;Office;
X-TBA-Preset=google-microsoft"
    if [[ -r $file ]] && [[ $(cat "$file") == "$body" ]]; then return 0; fi
    changed
    if ((CHECK)); then dim "would write ~/.local/share/applications/tba-pwa-$id.desktop"; return 0; fi
    mkdir -p "$APPS_DIR"; printf '%s\n' "$body" > "$file"
}
pwa_refresh() { ((CHECK)) || ! command -v update-desktop-database >/dev/null || update-desktop-database -q "$APPS_DIR"; }

# ── the apps ────────────────────────────────────────────────────────────────────
app_chrome() {
    have_pkg google-chrome-stable && return 0
    # The .deb adds /etc/apt/sources.list.d/google-chrome.list itself, so updates come through apt.
    deb_url https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
}
app_google-pwas() {
    have_pkg google-chrome-stable || ((CHECK)) || { dim "needs Chrome (turn chrome on)"; return 3; }
    pwa google-chrome gmail "Gmail" https://mail.google.com/
    pwa google-chrome gdocs "Google Docs" https://docs.google.com/document/
    pwa google-chrome gsheets "Google Sheets" https://docs.google.com/spreadsheets/
    pwa google-chrome gslides "Google Slides" https://docs.google.com/presentation/
    pwa google-chrome gcalendar "Google Calendar" https://calendar.google.com/
    pwa google-chrome gkeep "Google Keep" https://keep.google.com/
    pwa google-chrome gmeet "Google Meet" https://meet.google.com/
    pwa google-chrome gphotos "Google Photos" https://photos.google.com/
    pwa google-chrome ytmusic "YouTube Music" https://music.youtube.com/
    pwa_refresh
}
app_gdrive() {
    apt_get rclone
    has_remote drive || dim "Google Drive: 'rclone config' (type drive), or Settings › Online Accounts › Google"
}
app_gcloud() {
    have_pkg google-cloud-cli && return 0
    key https://packages.cloud.google.com/apt/doc/apt-key.gpg /usr/share/keyrings/cloud.google.gpg
    put_root /etc/apt/sources.list.d/google-cloud-sdk.list \
        "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main"
    apt_get google-cloud-cli
}
app_android-studio() { snap_get android-studio --classic; }
app_flutter() { snap_get flutter --classic; }
app_earth() {
    have_pkg google-earth-pro-stable && return 0
    deb_url https://dl.google.com/dl/earth/client/current/google-earth-pro-stable_current_amd64.deb
}

app_edge() {
    have_pkg microsoft-edge-stable && return 0
    ms_key
    # Same file name the Edge package uses, so its own repo check finds it instead of adding a second one.
    put_root /etc/apt/sources.list.d/microsoft-edge.list \
        "deb [arch=amd64 signed-by=$MS_KEY] https://packages.microsoft.com/repos/edge stable main"
    apt_get microsoft-edge-stable
}
app_vscode() {
    have_pkg code && return 0
    ms_key
    ((CHECK)) || echo "code code/add-microsoft-repo boolean false" | sudo debconf-set-selections
    put_root /etc/apt/sources.list.d/vscode.sources "Types: deb
URIs: https://packages.microsoft.com/repos/code
Suites: stable
Components: main
Architectures: amd64
Signed-By: $MS_KEY"
    apt_get code
}
app_office-pwas() {
    have_pkg microsoft-edge-stable || ((CHECK)) || { dim "needs Edge (turn edge on)"; return 3; }
    pwa microsoft-edge outlook "Outlook" https://outlook.office.com/mail/
    pwa microsoft-edge word "Word" https://www.office.com/launch/word
    pwa microsoft-edge excel "Excel" https://www.office.com/launch/excel
    pwa microsoft-edge powerpoint "PowerPoint" https://www.office.com/launch/powerpoint
    pwa microsoft-edge onenote "OneNote" https://www.onenote.com/notebooks
    pwa microsoft-edge teams "Microsoft Teams" https://teams.microsoft.com/
    pwa_refresh
}
app_teams-for-linux() {
    have_pkg teams-for-linux && return 0
    if ((CHECK)); then dim "would install teams-for-linux (latest GitHub release .deb)"; changed; return 0; fi
    local url sum f
    read -r url sum < <(curl -fsSL https://api.github.com/repos/IsmaelMartinez/teams-for-linux/releases/latest | python3 -c '
import json, re, sys
d = json.load(sys.stdin)
a = next(x for x in d["assets"] if re.search(r"_amd64\.deb$", x["name"]))
print(a["browser_download_url"], (a.get("digest") or "").removeprefix("sha256:") or "-")') \
        || { say "teams-for-linux: could not reach GitHub"; return 1; }
    f=$WORK/$(basename "$url"); curl -fsSL -o "$f" "$url"
    if [[ $sum != - ]]; then echo "$sum  $f" | sha256sum -c --quiet
    else say "teams-for-linux: no checksum published, skipped"; return 3; fi
    sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "$f"
    changed
}
app_onedrive() {
    if [[ $ONEDRIVE_CLIENT == rclone ]]; then
        apt_get rclone
        has_remote onedrive || dim "OneDrive: 'rclone config' (type onedrive), then 'rclone mount onedrive: ~/OneDrive'"
        return 0
    fi
    # The onedrive package in the Ubuntu archive is years old; the author points to this OBS repo.
    local obs="https://download.opensuse.org/repositories/home:/npreining:/debian-ubuntu-onedrive/xUbuntu_$UBU"
    if ! have_pkg onedrive || ! grep -rqs npreining /etc/apt/sources.list.d/; then
        key "$obs/Release.key" /usr/share/keyrings/obs-onedrive.gpg
        put_root /etc/apt/sources.list.d/onedrive.list "deb [arch=amd64 signed-by=/usr/share/keyrings/obs-onedrive.gpg] $obs/ ./"
        apt_get onedrive
    fi
    dim "OneDrive: run 'onedrive' once to sign in, then 'systemctl --user enable --now onedrive'"
}
app_powershell() { have_pkg powershell && return 0; ms_prod; apt_get powershell; }
app_dotnet() { apt_get dotnet-sdk-8.0; }
app_azure-cli() {
    have_pkg azure-cli && return 0
    ms_key
    put_root /etc/apt/sources.list.d/azure-cli.sources "Types: deb
URIs: https://packages.microsoft.com/repos/azure-cli/
Suites: $CODENAME
Components: main
Architectures: amd64
Signed-By: $MS_KEY"
    apt_get azure-cli
}
app_rdp() { apt_get remmina remmina-plugin-rdp remmina-plugin-secret; }
app_mssql-tools() {
    have_pkg mssql-tools18 && return 0
    ms_prod
    ((CHECK)) || echo "msodbcsql18 msodbcsql/ACCEPT_EULA boolean true
mssql-tools18 mssql-tools/accept_eula boolean true" | sudo debconf-set-selections
    ACCEPT_EULA=Y; apt_get mssql-tools18 unixodbc-dev
    grep -qs /opt/mssql-tools18/bin "$HOME/.bashrc" || dim "sqlcmd is in /opt/mssql-tools18/bin (add it to PATH)"
}
app_sqlserver() {
    have_pkg mssql-server && return 0
    ms_key
    put_root /etc/apt/sources.list.d/mssql-server-2025.list \
        "deb [arch=amd64 signed-by=$MS_KEY] https://packages.microsoft.com/ubuntu/$UBU/mssql-server-2025 $CODENAME main"
    apt_get mssql-server
    dim "SQL Server: finish with 'sudo /opt/mssql/bin/mssql-conf setup' (edition and sa password)"
}
app_intune() { have_pkg intune-portal && return 0; ms_prod; apt_get intune-portal; }
app_defender() {
    have_pkg mdatp && return 0
    ms_prod; apt_get mdatp
    dim "Defender: onboard with the script from your organisation's Defender portal"
}

# ── run ─────────────────────────────────────────────────────────────────────────
((CHECK)) || sudo -v || die "sudo is needed for the apt and snap parts"
command -v curl >/dev/null || apt_get curl
command -v gpg >/dev/null || apt_get gpg

say "Google and Microsoft apps ${D}(conf: $CONF)${Z}"
failed=()
for a in "${APPS[@]}"; do
    IFS='|' read -r id _ what <<< "$a"
    [[ ${ON[$id]:-0} == 1 ]] || continue
    before=$(changes)
    set +e; ( set -e; "app_$id" ); rc=$?; set -e
    if ((rc == 3)); then say "$what: skipped"; continue; fi
    if ((rc)); then say "$what: failed, carrying on with the rest"; failed+=("$id"); continue; fi
    if (($(changes) > before)); then
        if ((CHECK)); then say "$what"; else ok "$what"; fi
    else ok "$what ${D}(already there)${Z}"
    fi
done

if ((CHECK)); then ok "check done, nothing changed"; else ok "preset done ($(changes) change(s))"; fi
if ((${#failed[@]})); then say "failed: ${failed[*]} (run again with --only ${failed[*]// /,} once fixed)"; exit 1; fi
