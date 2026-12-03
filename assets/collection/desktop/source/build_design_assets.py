#!/usr/bin/env python3
"""Build THE BLACK AGENCY's editable desktop design assets.

SVG/CSS/JSON/TOML/WAV generation uses only Python's standard library.
PNG and Xcursor exports require Inkscape and Pillow. Run --vectors-only to
regenerate editable sources without those optional rendering dependencies.
This script does not install assets or change desktop/system settings.
"""
from __future__ import annotations

import argparse
from array import array
import json
import math
from pathlib import Path
from html import escape
import re
import shutil
import struct
import subprocess
import sys
import wave
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
TOKENS = json.loads((ROOT / "branding/design-tokens.json").read_text())
PROFILES = TOKENS["profiles"]
BG = TOKENS["colors"]["canvas"]
SURFACE = TOKENS["colors"]["surface"]
TEXT = TOKENS["colors"]["text"]
MUTED = TOKENS["colors"]["muted"]
FONT = "DejaVu Sans, Liberation Sans, sans-serif"


def write(path: str | Path, text: str) -> Path:
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def svg(body: str, width=256, height=256, title="THE BLACK AGENCY") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img"><title>{title}</title>{body}</svg>\n')


def mark(accent: str) -> str:
    """Original companion geometry: the source logo is not altered or traced."""
    return f'''<g fill="none" stroke="{accent}" stroke-linejoin="round">
      <path d="M128 16 217 47 209 135Q201 192 128 236Q55 192 47 135L39 47Z" stroke-width="8"/>
      <path d="M65 57 128 35 191 57" stroke-width="2" opacity=".35"/>
    </g>
    <path fill="{accent}" fill-rule="evenodd" d="M128 55C87 55 66 77 68 109L74 131 81 151 95 164 99 188 114 202H142L157 188 161 164 175 151 182 131 188 109C190 77 169 55 128 55Z
      M79 111 119 123 111 144 88 140Z M177 111 137 123 145 144 168 140Z
      M128 138 117 157 123 164H133L139 157Z
      M109 170H116V190L110 186Z M123 170H130V195H123Z M137 170H144L143 186 137 191Z"/>
    <path d="M146 62 139 80 149 92 141 108" fill="none" stroke="{BG}" stroke-width="4" stroke-linejoin="miter"/>
    <path d="M58 52 72 48M184 48 198 52" fill="none" stroke="{accent}" stroke-width="2"/>
    '''


def build_branding():
    for key, p in PROFILES.items():
        a = p["accent"]
        write(f"branding/{key}/mark.svg", svg(mark(a), title=f"TBA {p['title']} companion skull shield"))
        words = f'''<text x="0" y="60" font-family="{FONT}" font-size="55" font-weight="700" letter-spacing="4" fill="{TEXT}">THE BLACK AGENCY</text>
          <path d="M0 90H92" stroke="{a}" stroke-width="4"/>
          <text x="110" y="96" font-family="DejaVu Sans Mono,monospace" font-size="14" letter-spacing="5" fill="{MUTED}">PERSONAL DESKTOP EDITION</text>'''
        write(f"branding/{key}/wordmark.svg", svg(words, 760, 128, f"THE BLACK AGENCY {p['title']} wordmark"))
        lockup = f'''<g transform="translate(0,4) scale(.72)">{mark(a)}</g>
         <text x="207" y="84" font-family="{FONT}" font-size="43" font-weight="700" letter-spacing="2" fill="{TEXT}">THE BLACK</text>
         <text x="207" y="137" font-family="{FONT}" font-size="43" font-weight="700" letter-spacing="8" fill="{a}">AGENCY</text>
         <path d="M209 160H630" stroke="{a}" stroke-width="1" opacity=".35"/>'''
        write(f"branding/{key}/lockup.svg", svg(lockup, 660, 190, f"TBA {p['title']} horizontal lockup"))
        avatar = f'<rect width="512" height="512" rx="100" fill="{BG}"/><rect x="16" y="16" width="480" height="480" rx="86" stroke="{p["soft"]}" stroke-width="2" fill="none"/><g transform="translate(64,64) scale(1.5)">{mark(a)}</g>'
        write(f"branding/{key}/avatar.svg", svg(avatar, 512, 512, f"TBA {p['title']} account avatar"))
    write("branding/README.md", """# THE BLACK AGENCY — identity assets

These are **new companion marks**, simplified for desktop use and inspired by
the skull-and-shield motif in the supplied `tba_profilepicture.png`. They are
not exact vector traces. Original supplied artwork is preserved separately.

Each profile provides an editable transparent `mark.svg`, `wordmark.svg`,
`lockup.svg`, an account-avatar composition, and PNG exports. Text remains
editable. DejaVu Sans / Liberation Sans are suggested system fonts; font files
are not redistributed. The mark itself is entirely font-independent.

| Profile | Accent | Canvas | Surface | Primary text |
| --- | --- | --- | --- | --- |
| Redline | `#FF1744` | `#050608` | `#121317` | `#E5E7EB` |
| Signal | `#27F3FF` | `#050608` | `#121317` | `#E5E7EB` |
| Blackout | `#C1C7D0` | `#050608` | `#121317` | `#E5E7EB` |
| Void Black (default) | `#FF1744` | `#050608` | `#121317` | `#E5E7EB` |

Use the emblem without text below 64 px. Leave at least one eighth of its width
clear around it. Keep the light wordmarks on dark backgrounds. No government,
security certification, or Zorin endorsement is asserted by these assets.
""")


# The 64 px drawings deliberately use a shared grid, generous optical padding,
# two weights, and recognisable silhouettes. All are newly authored vectors.
GLYPHS = {
"folder": '<path d="M13 23h14l5 5h19v22H13Z"/><path d="M13 30h38"/>',
"home": '<path d="m13 31 19-16 19 16M19 29v21h26V29M28 50V37h8v13"/>',
"download": '<path d="M32 14v26m-10-9 10 10 10-10M15 43v8h34v-8"/>',
"upload": '<path d="M32 43V17m-10 9 10-10 10 10M15 43v8h34v-8"/>',
"document": '<path d="M18 13h20l9 9v29H18ZM38 13v12h9M25 33h15M25 40h12"/>',
"code": '<path d="m23 21-12 11 12 11m18-22 12 11-12 11M37 15 27 49"/>',
"terminal": '<rect x="12" y="15" width="40" height="34" rx="4"/><path d="m19 25 9 7-9 7M33 40h11"/>',
"browser": '<circle cx="32" cy="32" r="20"/><path d="M12 32h40M32 12c-13 11-13 29 0 40 13-11 13-29 0-40M16 21h32M16 43h32"/>',
"settings": '<path d="m26 12 1 6-6 3-5-3-5 9 5 4v6l-5 4 5 9 6-3 5 3 1 5h10l1-6 5-3 6 3 5-9-5-4v-6l5-4-5-9-6 3-5-3-1-6Z" transform="translate(0,-2) scale(1,.98)"/><circle cx="32" cy="32" r="7"/>',
"shield": '<path d="M32 12 49 19v16Q45 47 32 53 19 47 15 35V19Z"/><path d="m23 31 6 6 13-14"/>',
"search": '<circle cx="28" cy="27" r="14"/><path d="m38 38 13 13"/>',
"network": '<rect x="24" y="12" width="16" height="12" rx="2"/><rect x="8" y="43" width="14" height="10" rx="2"/><rect x="25" y="43" width="14" height="10" rx="2"/><rect x="42" y="43" width="14" height="10" rx="2"/><path d="M32 24v19M15 43V34h34v9"/>',
"cloud": '<path d="M18 47a11 11 0 0 1-1-22 16 16 0 0 1 30-2 12 12 0 0 1 0 24Z"/><path d="m27 36 5-5 5 5M32 31v13"/>',
"media": '<rect x="12" y="15" width="40" height="34" rx="4"/><path d="m27 24 14 8-14 8Z"/>',
"audio": '<path d="M25 43V19l23-5v25M25 27l23-5"/><ellipse cx="18" cy="45" rx="7" ry="5"/><ellipse cx="41" cy="41" rx="7" ry="5"/>',
"camera": '<path d="M12 24h10l4-7h12l4 7h10v25H12Z"/><circle cx="32" cy="35" r="8"/><path d="M46 29h1"/>',
"monitor": '<rect x="11" y="14" width="42" height="30" rx="3"/><path d="M32 44v8M23 52h18M17 37h30"/>',
"mail": '<rect x="11" y="19" width="42" height="29" rx="3"/><path d="m13 22 19 14 19-14M13 46l12-12M51 46 39 34"/>',
"clock": '<circle cx="32" cy="32" r="20"/><path d="M32 19v14l9 6M32 12v3M12 32h3M49 32h3M32 49v3"/>',
"tools": '<path d="m20 11 9 9-4 7-8 1-8-9a14 14 0 0 0 18 19l14 14a7 7 0 0 0 10-10L37 28a14 14 0 0 0-17-17Z"/><path d="m42 43 3 3"/>',
"calendar": '<rect x="13" y="17" width="38" height="35" rx="3"/><path d="M22 11v12M42 11v12M13 28h38M23 36h4M37 36h4M23 44h4M37 44h4"/>',
"vpn": '<rect x="16" y="28" width="32" height="24" rx="4"/><path d="M23 28V20a9 9 0 0 1 18 0v8M32 37v7"/>',
"archive": '<path d="M13 15h38v10H13ZM16 25v27h32V25M27 34h10M32 34v7"/>',
"trash": '<path d="M13 20h38M24 20v-6h16v6M18 20l3 32h22l3-32M28 28v16M36 28v16"/>',
"charts": '<path d="M13 12v40h40M21 44V32h6v12M33 44V24h6v20M45 44V16h6v28"/>',
"usb": '<path d="M32 51V13m-5 7 5-7 5 7M32 39 20 31v-9M32 33l12-8v-7"/><circle cx="20" cy="19" r="3"/><rect x="41" y="12" width="6" height="6"/><circle cx="32" cy="50" r="4"/>',
"appgrid": '<rect x="13" y="13" width="15" height="15" rx="3"/><rect x="36" y="13" width="15" height="15" rx="3"/><rect x="13" y="36" width="15" height="15" rx="3"/><rect x="36" y="36" width="15" height="15" rx="3"/>',
"people": '<circle cx="26" cy="23" r="9"/><path d="M10 51v-7a16 16 0 0 1 32 0v7M41 15a8 8 0 0 1 0 16M47 37a13 13 0 0 1 8 12v2"/>',
"notification": '<path d="M19 28a13 13 0 0 1 26 0v10l6 9H13l6-9ZM27 52h10M30 12h4"/>',
"layers": '<path d="m10 23 22-12 22 12-22 12Zm0 11 22 12 22-12M10 45l22 12 22-12"/>',
"image": '<rect x="12" y="13" width="40" height="38" rx="3"/><circle cx="24" cy="24" r="4"/><path d="m13 43 11-10 9 7 9-14 10 15"/>',
"calculator": '<rect x="18" y="11" width="28" height="43" rx="3"/><path d="M24 18h16v9H24ZM25 35h1M37 35h1M25 43h1M37 43h1"/>',
"power": '<path d="M32 10v23M20 17a21 21 0 1 0 24 0"/>',
"refresh": '<path d="M49 25a18 18 0 0 0-31-8l-6 8m0-12v12h12M15 39a18 18 0 0 0 31 8l6-8m0 12V39H40"/>',
"backup": '<path d="M18 22a19 19 0 1 1-4 22M12 13v13h13M32 20v14l9 6"/>',
"disk": '<path d="M18 13h28l8 31v8H10v-8ZM10 43h44M17 47h1M24 47h1"/><ellipse cx="32" cy="27" rx="10" ry="6"/>',
"bluetooth": '<path d="m32 10 14 12-28 20M32 54l14-12-28-20M32 10v44"/>',
"wifi": '<path d="M8 25a36 36 0 0 1 48 0M16 34a24 24 0 0 1 32 0M24 43a12 12 0 0 1 16 0"/><circle cx="32" cy="51" r="1.5"/>',
"battery": '<rect x="10" y="21" width="41" height="25" rx="3"/><path d="M55 29v9M18 28v11M25 28v11M32 28v11M39 28v11"/>',
"volume": '<path d="M10 26h10l13-11v36L20 40H10ZM40 23a13 13 0 0 1 0 20M46 15a23 23 0 0 1 0 36"/>',
"help": '<circle cx="32" cy="32" r="21"/><path d="M24 24a8 8 0 1 1 12 7c-4 2-4 5-4 7M32 45h.01"/>',
"check": '<path d="m16 32 11 11 23-24"/>',
"close": '<path d="m18 18 28 28M46 18 18 46"/>',
"warning": '<path d="m32 11 24 42H8ZM32 25v13M32 45h.01"/>',
"git": '<path d="M19 17v28a7 7 0 0 0 14 0V29a7 7 0 0 1 7-7h6"/><circle cx="19" cy="14" r="5"/><circle cx="46" cy="22" r="5"/><circle cx="33" cy="45" r="5"/>',
"container": '<path d="m10 22 22-12 22 12v24L32 58 10 46ZM10 22l22 12 22-12M32 34v24M21 16l22 12M43 28v12"/>',
"brain": '<path d="M32 17c-8-10-21-2-18 8-10 5-8 18 1 20 0 10 13 14 17 5 4 9 17 5 17-5 9-2 11-15 1-20 3-10-10-18-18-8ZM32 17v33M18 26l7 5-7 8M46 26l-7 5 7 8"/>',
"book": '<path d="M10 15h12a14 14 0 0 1 10 5 14 14 0 0 1 10-5h12v34H42a14 14 0 0 0-10 5 14 14 0 0 0-10-5H10ZM32 20v34M17 25h7M17 33h7M40 25h7M40 33h7"/>',
# build 1.3: sixteen more, so applications of one kind no longer all share "image", "media" or "document"
"sheet": '<rect x="11" y="13" width="42" height="38" rx="3"/><path d="M11 25h42M11 38h42M25 13v38M39 25v26"/>',
"slides": '<rect x="9" y="12" width="46" height="30" rx="3"/><path d="M32 42v8M22 54l10-4 10 4M19 34v-7M27 34V21M35 34v-9M43 34V19"/>',
"pen": '<path d="M32 8 44 34 32 52 20 34ZM32 8v25"/><circle cx="32" cy="36" r="3"/><path d="M22 57h20"/>',
"brush": '<path d="M44 8 54 18 31 41 23 33ZM23 33c-8 0-10 7-9 13-2 3-4 3-6 3 6 6 21 6 23-8"/>',
"cube": '<path d="M32 8 53 20v24L32 56 11 44V20ZM11 20l21 12 21-12M32 32v24"/>',
"film": '<rect x="9" y="14" width="46" height="36" rx="3"/><path d="M9 24h46M9 40h46M19 14v10M32 14v10M45 14v10M19 40v10M32 40v10M45 40v10"/>',
"mic": '<rect x="24" y="8" width="16" height="28" rx="8"/><path d="M16 30a16 16 0 0 0 32 0M32 46v10M23 56h18"/>',
"key": '<circle cx="21" cy="32" r="11"/><path d="M32 32h24M46 32v9M54 32v6"/>',
"map": '<path d="M9 16 24 10l16 6 15-6v38l-15 6-16-6-15 6ZM24 10v38M40 16v38"/>',
"printer": '<path d="M19 22V10h26v12M19 44h-8V24a2 2 0 0 1 2-2h38a2 2 0 0 1 2 2v20h-8"/><rect x="19" y="36" width="26" height="18"/><path d="M25 43h14M25 48h10"/>',
"sliders": '<path d="M10 18h22M42 18h12M10 32h8M28 32h26M10 46h26M46 46h8"/><circle cx="37" cy="18" r="5"/><circle cx="23" cy="32" r="5"/><circle cx="41" cy="46" r="5"/>',
"type": '<path d="M14 52 30 12h4l16 40M21 38h22"/>',
"weather": '<circle cx="24" cy="24" r="8"/><path d="M24 8v4M10 24H6M12 13l3 3M36 13l-3 3"/><path d="M26 52h22a9 9 0 0 0 0-18 13 13 0 0 0-25 4 7 7 0 0 0 3 14Z"/>',
"rss": '<circle cx="16" cy="48" r="4"/><path d="M12 30a22 22 0 0 1 22 22M12 14a38 38 0 0 1 38 38"/>',
"remote": '<rect x="8" y="12" width="48" height="32" rx="3"/><path d="M24 54h16M32 44v10M25 35l13-12M38 32v-9h-9"/>',
"clipboard": '<rect x="16" y="14" width="32" height="40" rx="3"/><path d="M25 14v-4h14v4M24 28h16M24 36h16M24 44h10"/>',
}

ALIASES = {
"apps": {
 "terminal": ["utilities-terminal", "org.gnome.Terminal", "gnome-terminal", "com.mitchellh.ghostty", "kitty", "foot", "org.xfce.terminal", "org.xfce.terminalemulator", "Alacritty"],
 "folder": ["org.gnome.Nautilus", "system-file-manager", "org.gnome.Files", "org.xfce.thunar", "org.xfce.filemanager"],
 "browser": ["firefox", "firefox-esr", "google-chrome", "chromium", "org.gnome.Epiphany", "web-browser", "brave-browser", "org.xfce.webbrowser", "webapp-manager"],
 "code": ["code", "visual-studio-code", "vscodium", "windsurf", "cursor", "dev.zed.Zed", "vscode", "gvim", "nvim", "com.google.AndroidStudio", "org.gnome.Meld", "org.gtk.Demo4", "org.gtk.gtk4.NodeEditor", "org.gtk.IconBrowser4", "org.gtk.PrintEditor4", "org.gtk.WidgetFactory4"],
 "settings": ["org.gnome.Settings", "preferences-system", "org.gnome.tweaks", "zorin-appearance", "alacarte", "ibus-setup", "input-keyboard", "preferences-desktop-locale", "session-properties", "com.mattjakeman.ExtensionManager", "org.xfce.settings.manager", "org.xfce.settings.editor", "org.xfce.settings.accessibility", "org.xfce.settings.appearance", "org.xfce.settings.color", "org.xfce.settings.default-applications", "org.xfce.settings.keyboard", "org.xfce.settings.mouse", "org.xfce.terminal-settings", "org.xfce.panel", "org.xfce.session", "org.xfce.workspaces", "org.xfce.xfdesktop", "org.xfce.xfwm4", "org.xfce.xfwm4-tweaks"],
 "shield": ["tba-control", "org.gnome.Security", "tba-agency", "gufw", "org.freedesktop.MalcontentControl", "com.github.tchx84.Flatseal"],
 "appgrid": ["org.gnome.Software", "system-software-install", "zorin-app-store", "software-properties", "org.xfce.appfinder", "wine"],
 "calculator": ["org.gnome.Calculator", "accessories-calculator", "fr.free.Homebank", "org.nickvision.money"],
 "calendar": ["org.gnome.Calendar", "x-office-calendar", "io.github.alainm23.planify", "com.odnoyko.valot"],
 "mail": ["org.gnome.Geary", "thunderbird", "internet-mail", "evolution", "org.xfce.mailreader"],
 "media": ["org.gnome.Totem", "vlc", "multimedia-video-player", "org.videolan.VLC"],
 "audio": ["org.gnome.Music", "rhythmbox", "spotify", "org.gnome.Rhythmbox3", "com.spotify.Client", "com.rafaelmardojai.Blanket", "io.github.revisto.drum-machine"],
 "image": ["org.gnome.Loupe", "org.gnome.eog", "org.gnome.Photos", "org.gnome.Shotwell", "org.darktable.Darktable", "io.gitlab.theevilskeleton.Upscaler", "be.alexandervanhee.gradia", "com.github.finefindus.eyedropper", "org.gnome.SimpleScan"],
 "camera": ["org.gnome.Snapshot", "org.gnome.Cheese"],
 "document": ["org.gnome.TextEditor", "org.gnome.gedit", "accessories-text-editor", "libreoffice-writer", "libreoffice-startcenter", "org.gnome.Evince", "org.gnome.gitlab.somas.Apostrophe", "com.github.xournalpp.xournalpp", "org.gnome.Logs", "io.github.wezzside.TbaLabelStudio"],
 "charts": ["org.gnome.SystemMonitor", "utilities-system-monitor", "io.missioncenter.MissionCenter", "btop", "org.gnome.PowerStats"],
 "archive": ["org.gnome.FileRoller", "org.gnome.ArchiveManager"],
 "disk": ["org.gnome.DiskUtility", "gnome-disks", "org.gnome.baobab", "brasero", "cubic"],
 "backup": ["org.gnome.DejaDup", "deja-dup"],
 "help": ["org.gnome.Yelp", "help-browser", "org.gnome.Tour", "org.xfce.about"],
 "clock": ["org.gnome.clocks", "io.gitlab.idevecore.Pomodoro", "org.gnome.Solanum"],
 "network": ["nm-connection-editor", "network-manager", "preferences-system-network", "nl.tba.NetWatch", "tba-ipam", "zorin-connect"],
 "git": ["gitg", "org.gnome.gitg"],
 "container": ["docker-desktop", "com.github.marhkb.Pods"],
 "book": ["obsidian", "com.github.johnfactotum.Foliate", "com.logseq.Logseq", "tba-roadmapcentrum"],
 "sheet": ["libreoffice-calc", "x-office-spreadsheet"],
 "slides": ["libreoffice-impress", "x-office-presentation"],
 "pen": ["org.inkscape.Inkscape", "libreoffice-draw", "net.scribus.Scribus"],
 "brush": ["gimp", "org.kde.krita", "io.github.OpenToonz"],
 "cube": ["org.blender.Blender", "org.freecad.FreeCAD", "librecad"],
 "film": ["org.kde.kdenlive", "fr.handbrake.ghb", "com.obsproject.Studio"],
 "mic": ["org.gnome.SoundRecorder", "org.audacityteam.Audacity", "org.ardour.Ardour"],
 "key": ["keepassxc", "org.gnome.seahorse.Application", "org.gnome.World.Secrets"],
 "map": ["org.gnome.Maps"],
 "printer": ["printer"],
 "sliders": ["com.github.wwmm.easyeffects", "org.mixxx.Mixxx"],
 "type": ["org.gnome.font-viewer", "org.gnome.Characters"],
 "weather": ["org.gnome.Weather"],
 "rss": ["io.gitlab.news_flash.NewsFlash"],
 "remote": ["org.remmina.Remmina", "rustdesk", "org.deskflow.deskflow", "org.gnome.NetworkDisplays", "org.xfce.settings.display"],
 "clipboard": ["copyq", "espanso"],
 "refresh": ["system-software-update", "zorin-os-upgrader"],
 "cloud": ["syncthing"],
 "upload": ["app.drey.Warp"],
 "download": ["de.haeckerfelix.Fragments"],
 "people": ["org.gnome.Contacts"],
 "power": ["xfsm-logout"],
 "vpn": ["zero-trust-orange"],
 "brain": ["lm-studio", "ollama", "com.jeffser.Alpaca", "io.github.phase1geo.minder"],
},
"places": {
 "folder": ["folder", "folder-open", "inode-directory"],
 "home": ["user-home", "folder-home"],
 "download": ["folder-download"],
 "document": ["folder-documents"],
 "monitor": ["user-desktop", "folder-desktop"],
 "audio": ["folder-music"],
 "image": ["folder-pictures"],
 "media": ["folder-videos"],
 "people": ["folder-publicshare"],
 "layers": ["folder-templates"],
 "network": ["network-workgroup", "network-server"],
 "cloud": ["folder-remote"],
 "trash": ["user-trash", "user-trash-full"],
 "disk": ["drive-harddisk", "drive-harddisk-solidstate"],
 "usb": ["drive-removable-media", "drive-removable-media-usb"],
 "code": ["folder-development"],
},
"categories": {
 "code": ["applications-development"], "settings": ["applications-system"],
 "browser": ["applications-internet"], "audio": ["applications-multimedia"],
 "tools": ["applications-utilities", "applications-accessories"],
 "document": ["applications-office"], "image": ["applications-graphics"],
 "shield": ["applications-security"], "appgrid": ["applications-other"],
 "book": ["applications-education"],
},
"actions": {
 "search": ["system-search"], "refresh": ["view-refresh"],
 "power": ["system-shutdown"], "vpn": ["system-lock-screen"],
 "check": ["emblem-default"], "close": ["window-close"],
 "download": ["document-save"], "upload": ["document-send"],
 "backup": ["document-revert"],
},
# File types, so Files shows the same pictograms as the app grid (build 1.3, C3).
"mimetypes": {
 "document": ["text-x-generic", "text-plain", "x-office-document", "application-pdf", "application-msword", "application-vnd.oasis.opendocument.text", "application-rtf"],
 "sheet": ["x-office-spreadsheet", "application-vnd.oasis.opendocument.spreadsheet", "application-vnd.ms-excel", "text-csv"],
 "slides": ["x-office-presentation", "application-vnd.oasis.opendocument.presentation", "application-vnd.ms-powerpoint"],
 "image": ["image-x-generic"],
 "film": ["video-x-generic"],
 "audio": ["audio-x-generic"],
 "archive": ["package-x-generic", "application-x-archive", "application-zip", "application-x-tar", "application-x-compressed-tar", "application-x-7z-compressed", "application-x-deb"],
 "code": ["text-x-script", "text-x-python", "text-html", "text-x-csrc", "text-css", "application-json", "application-xml", "application-javascript", "application-x-shellscript"],
 "type": ["font-x-generic"],
 "terminal": ["application-x-executable"],
 "disk": ["application-x-cd-image", "application-x-raw-disk-image"],
 "key": ["application-pgp-keys", "application-pgp-encrypted", "application-x-x509-ca-cert"],
 "book": ["application-epub+zip"],
},
"status": {
 "wifi": ["network-wireless"], "bluetooth": ["bluetooth-active"],
 "battery": ["battery-full"], "volume": ["audio-volume-high"],
 "notification": ["preferences-system-notifications"],
 "warning": ["dialog-warning"], "help": ["dialog-information"],
 "close": ["dialog-error"], "shield": ["security-high"],
}
}


# --- symbolic status set for the top bar and quick settings (build 1.3, C2) -------------------
# Drawn as strokes like the pictograms; DIM marks the inactive part of a level icon.
DIM = '<g opacity=".35">{}</g>'
_WIFI_ARCS = ['<path d="M12 27a28 28 0 0 1 40 0"/>', '<path d="M19 35a18 18 0 0 1 26 0"/>', '<path d="M26 43a8 8 0 0 1 12 0"/>']
_WIFI_DOT = '<path d="M32 51h.01"/>'
_SPEAKER = '<path d="M10 26h9l11-9v30l-11-9h-9Z"/>'
_WAVES = ['<path d="M38 26a9 9 0 0 1 0 12"/>', '<path d="M44 20a17 17 0 0 1 0 24"/>', '<path d="M50 14a25 25 0 0 1 0 36"/>']
_MIC = '<rect x="25" y="8" width="14" height="26" rx="7"/><path d="M17 30a15 15 0 0 0 30 0M32 45v9M24 56h16"/>'
_SLASH = '<path d="M12 12 52 52"/>'
_BATTERY = '<rect x="7" y="20" width="44" height="24" rx="4"/><path d="M56 28v8"/>'
_BOLT = '<path d="M33 11 21 34h9l-3 19 15-25h-9Z" fill="{ink}" stroke="none"/>'


def _wifi(level):
    """level 4 = excellent ... 0 = none; inactive arcs are dimmed."""
    lit = _WIFI_ARCS[4 - level:] if level > 1 else []
    dim = [a for a in _WIFI_ARCS if a not in lit]
    dot = _WIFI_DOT if level > 0 else DIM.format(_WIFI_DOT)
    return (DIM.format("".join(dim)) if dim else "") + "".join(lit) + dot


def _battery(level, charging=False):
    width = round(36 * level / 100, 1)
    fill = f'<rect x="11" y="24" width="{width}" height="16" rx="1.5" fill="{{ink}}" stroke="none"/>' if width else ""
    return _BATTERY + (DIM.format(fill) + _BOLT if charging else fill)


SYMBOLIC_STATUS = {
 **{f"network-wireless-signal-{name}": _wifi(level) for level, name in enumerate(["none", "weak", "ok", "good", "excellent"])},
 "network-wireless-offline": DIM.format("".join(_WIFI_ARCS) + _WIFI_DOT) + _SLASH,
 "network-wired": '<path d="M26 10h12v12H26ZM10 42h12v12H10ZM42 42h12v12H42ZM32 22v10M16 42V32h32v10"/>',
 "bluetooth-disabled": DIM.format(GLYPHS["bluetooth"]) + _SLASH,
 "audio-volume-low": _SPEAKER + _WAVES[0] + DIM.format(_WAVES[1] + _WAVES[2]),
 "audio-volume-medium": _SPEAKER + _WAVES[0] + _WAVES[1] + DIM.format(_WAVES[2]),
 "audio-volume-muted": _SPEAKER + '<path d="m40 26 12 12m0-12-12 12"/>',
 **{f"battery-level-{level}": _battery(level) for level in range(0, 101, 10)},
 **{f"battery-level-{level}-charging": _battery(level, True) for level in range(0, 101, 10)},
 "display-brightness": '<circle cx="32" cy="32" r="9"/><path d="M32 8v6M32 50v6M8 32h6M50 32h6M15 15l4 4M45 45l4 4M49 15l-4 4M19 45l-4 4"/>',
 "microphone-sensitivity-high": _MIC,
 "microphone-sensitivity-medium": _MIC,
 "microphone-sensitivity-low": _MIC,
 "microphone-sensitivity-muted": DIM.format(_MIC) + _SLASH,
 "camera-web": '<circle cx="32" cy="27" r="17"/><circle cx="32" cy="27" r="6"/><path d="M20 55h24M26 43l-3 12M38 43l3 12"/>',
 "airplane-mode": '<path d="M32 8c3 0 4 4 4 8v10l18 12v6l-18-6v10l6 5v4l-10-3-10 3v-4l6-5V38l-18 6v-6l18-12V16c0-4 1-8 4-8Z"/>',
 "network-vpn": '<path d="M32 10 50 17v14q-4 14-18 21-14-7-18-21V17Z"/><path d="M32 27v10"/>',
 "night-light": '<path d="M40 10a22 22 0 1 0 14 34 18 18 0 0 1-14-34Z"/>',
 "input-keyboard": '<rect x="7" y="18" width="50" height="28" rx="4"/><path d="M15 27h.01M23 27h.01M31 27h.01M39 27h.01M47 27h.01M20 37h24"/>',
 "notifications-disabled": DIM.format(GLYPHS["notification"]) + _SLASH,
}


def symbolic_source(drawing):
    body = drawing.replace("{ink}", TEXT)
    return svg(f'<g fill="none" stroke="{TEXT}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">{body}</g>',
               64, 64, "TBA symbolic icon")


def icon(glyph: str, p: dict, symbolic=False) -> str:
    if glyph == "shield":
        drawing = f'<g transform="translate(13,12) scale(.15)">{mark(p["accent"] if not symbolic else TEXT)}</g>'
    else:
        drawing = f'<g fill="none" stroke="{TEXT if symbolic else p["accent"]}" stroke-width="{3.5 if symbolic else 2.2}" stroke-linecap="round" stroke-linejoin="round">{GLYPHS[glyph]}</g>'
    if symbolic:
        return svg(drawing, 64, 64, f"TBA {glyph} symbolic icon")
    base = f'''<defs><linearGradient id="tile" x2="0" y2="1"><stop stop-color="#1B2029"/><stop offset="1" stop-color="#090C11"/></linearGradient></defs>
      <rect x="2" y="2" width="60" height="60" rx="15" fill="url(#tile)"/>
      <rect x="2.5" y="2.5" width="59" height="59" rx="14.5" fill="none" stroke="#303641"/>
      <path d="M16 59H27" stroke="{p['accent']}" stroke-width="1.5" opacity=".75"/>
      <g transform="translate(5,5) scale(.84)">{drawing}</g>'''
    return svg(base, 64, 64, f"TBA {p['title']} {glyph} icon")


def build_icons():
    for key, p in PROFILES.items():
        theme = p.get("theme", f"TBA-{p['title']}")
        directories = [f"scalable/{c}" for c in ALIASES] + ["symbolic/status", "symbolic/actions"]
        index = f"[Icon Theme]\nName={theme}\nComment=THE BLACK AGENCY {p['title']} desktop companion icons\nInherits=ZorinGrey-Dark,Adwaita,hicolor\nExample=utilities-terminal\nDirectories={','.join(directories)}\n"
        for directory in directories:
            context = directory.split("/")[-1].capitalize()
            if context == "Apps": context = "Applications"
            if context == "Mimetypes": context = "MimeTypes"
            index += f"\n[{directory}]\nSize={16 if directory.startswith('symbolic') else 48}\nMinSize=16\nMaxSize=512\nType=Scalable\nContext={context}\n"
        write(f"icons/{theme}/index.theme", index)
        for context, mapping in ALIASES.items():
            for glyph, names in mapping.items():
                content = icon(glyph, p)
                for name in names:
                    write(f"icons/{theme}/scalable/{context}/{name}.svg", content)
                if context in ("status", "actions"):
                    for name in names:
                        write(f"icons/{theme}/symbolic-source/{context}/{name}-symbolic.svg", icon(glyph, p, True))
        for name, drawing in SYMBOLIC_STATUS.items():
            write(f"icons/{theme}/symbolic-source/status/{name}-symbolic.svg", symbolic_source(drawing))
        # A complete design source set also exposes unique glyphs, independent
        # of desktop application names or current application installation.
        for glyph in GLYPHS:
            write(f"icons/{theme}/scalable/apps/tba-{glyph}.svg", icon(glyph, p))
        write(f"icons/{theme}/README.md", f"""# {theme}

Newly authored TBA companion icons. Standard desktop names are provided as
independent copies, so ZIP extraction does not depend on symbolic links.
Applications with no matching icon inherit their standard Adwaita/hicolor icon.
Third-party app names identify aliases only; their official logos are not
reproduced. SVG files are scalable from 16 to 512 px.

The optional cursor set in `cursors/` uses the same profile accent and contains
24, 32, 48 and 64 px raster representations in each Xcursor file; `wait` is animated. Cursor source SVGs
are in `cursor-source/`. Activation is manual; default installation does not
change the pointer. On GNOME, select `{theme}` as the cursor theme using a
compatible appearance tool, or inspect your current value and use:

```sh
gsettings get org.gnome.desktop.interface cursor-theme
gsettings set org.gnome.desktop.interface cursor-theme '{theme}'
```

Record the first command's value to restore it. Cursor activation and Wayland
application consistency require validation on your actual desktop. `wait` is
animated; `progress` is static.
""")
    write("icons/README.md", """# Icon collection

The three profiles share geometry, spacing, and desktop-name aliases. The
`tba-*.svg` files are the editable primary pictograms; matching system and
application aliases are supplied alongside them. No application is installed
or reconfigured by the icons. Symbolic variants have transparent canvases and
single-colour geometry for system menus.
""")
    for key,p in PROFILES.items():
        rows=-(-len(GLYPHS)//8); height=256+rows*124
        body=f'<rect width="1200" height="{height}" fill="{BG}"/>'
        body+=f'<text x="48" y="61" font-family="{FONT}" font-size="14" letter-spacing="4" fill="{p["accent"]}">THE BLACK AGENCY / {p["title"].upper()}</text>'
        body+=f'<text x="48" y="113" font-family="{FONT}" font-size="35" font-weight="700" fill="{TEXT}">A coherent desktop, down to the icon.</text>'
        body+=f'<text x="48" y="146" font-family="{FONT}" font-size="15" fill="{MUTED}">{len(GLYPHS)} original pictograms · scalable vectors · shared geometry</text>'
        for i,glyph in enumerate(GLYPHS):
            x=48+(i%8)*139;y=192+(i//8)*124
            drawing=icon(glyph,p).split('</title>',1)[1].rsplit('</svg>',1)[0]
            body+=f'<g transform="translate({x+24},{y}) scale(1.1)">{drawing}</g>'
            body+=f'<text x="{x+59}" y="{y+94}" text-anchor="middle" font-family="DejaVu Sans Mono,monospace" font-size="12" fill="{MUTED}">{glyph}</text>'
        body+=f'<path d="M48 {height-44}H1152" stroke="#303641"/><text x="48" y="{height-20}" font-family="{FONT}" font-size="12" fill="{MUTED}">DESKTOP COMPANION COLLECTION  /  01</text>'
        write(f"branding/{key}/icon-catalogue.svg",svg(body,1200,height,f"TBA {p['title']} icon catalogue"))


GTK_CSS = r'''/* TBA __TITLE__ — GTK 3 companion theme.
 * Starts from GTK's built-in Adwaita dark widget coverage.
 * This is not a libadwaita/GTK 4 theme; no global GTK 4 CSS is installed.
 */
@import url("resource:///org/gtk/libgtk/theme/Adwaita/gtk-contained-dark.css");
@define-color theme_bg_color #121317;
@define-color theme_fg_color #E5E7EB;
@define-color theme_base_color #0B0E13;
@define-color theme_text_color #E5E7EB;
@define-color theme_selected_bg_color __ACCENT__;
@define-color theme_selected_fg_color #050608;
@define-color theme_unfocused_bg_color #121317;
@define-color theme_unfocused_fg_color #9CA8B8;
@define-color borders #303641;
@define-color accent_color __ACCENT__;
@define-color accent_bg_color __ACCENT__;
@define-color accent_fg_color #050608;
@define-color warning_color #FFBD66;
@define-color error_color #FF6B81;
@define-color success_color #75D6A2;

window, .background { background-color: #121317; color: #E5E7EB; }
window:backdrop { color: #9CA8B8; }
headerbar, .titlebar {
  background-image: none; background-color: #101319;
  border-color: #303641; box-shadow: inset 0 -1px #252C36;
  padding: 8px; min-height: 34px;
}
headerbar:backdrop { background-color: #101216; }
headerbar .title { font-weight: bold; }
headerbar .subtitle, .dim-label { color: #9CA8B8; }
headerbar button { background-color: transparent; background-image: none; box-shadow: none; }
button {
  background-image: none; background-color: #1B2029; color: #E5E7EB;
  border: 1px solid #343D49; border-radius: 8px; padding: 6px 12px;
  min-height: 20px; box-shadow: none; text-shadow: none;
  transition: 120ms ease-out;
}
button:hover { background-color: #252D38; border-color: #536070; }
button:active, button:checked { background-color: __SOFT__; border-color: __ACCENT__; }
button:disabled { background-color: #15191F; border-color: #252C35; color: #748091; }
button.suggested-action {
  background-color: __ACCENT__; color: #050608; border-color: __ACCENT__;
  font-weight: bold;
}
button.suggested-action:hover { background-color: shade(__ACCENT__, 1.1); }
button.destructive-action { background-color: #421E2B; color: #FF95A8; border-color: #81334A; }
button.flat { background: none; border-color: transparent; }
button.flat:hover { background-color: #252D38; }
button:focus, entry:focus, spinbutton:focus, combobox:focus {
  border-color: __ACCENT__; outline-color: __ACCENT__; outline-offset: 2px;
}
entry, spinbutton:not(.vertical) {
  min-height: 28px; background-color: #0B0E13; color: #E5E7EB;
  background-image: none; border: 1px solid #394250; border-radius: 7px;
  box-shadow: none; padding: 5px 9px; caret-color: __ACCENT__;
}
entry:disabled { color: #748091; background-color: #13171D; }
entry selection, textview text selection, selection {
  background-color: __ACCENT__; color: #050608;
}
entry.error { border-color: #FF6B81; }
entry.warning { border-color: #FFBD66; }
textview, textview text, treeview.view, .view, iconview {
  background-color: #0B0E13; color: #E5E7EB;
}
treeview.view:selected, iconview:selected, .view:selected {
  background-color: __SOFT__; color: #E5E7EB;
}
treeview.view:selected:focus, iconview:selected:focus {
  background-color: __ACCENT__; color: #050608;
}
treeview header button { border-radius: 0; background-color: #171C24; }
.sidebar { background-color: #101319; border-color: #303641; }
.sidebar row { border-radius: 7px; margin: 2px 6px; padding: 4px; }
.sidebar row:selected { background-color: __SOFT__; color: #E5E7EB; }
.sidebar row:selected label, .sidebar row:selected image { color: #E5E7EB; }
list, list row { background-color: #121317; }
list row:hover { background-color: #1B2029; }
list row:selected { background-color: __SOFT__; }
notebook > header { background-color: #101319; border-color: #303641; }
notebook > header tabs > tab { border-radius: 6px 6px 0 0; padding: 8px 14px; }
notebook > header tabs > tab:checked { background-color: #1B2029; box-shadow: inset 0 -3px __ACCENT__; }
notebook > header tabs > tab:hover { background-color: #1B2029; }
notebook > stack { background-color: #121317; border-color: #303641; }
menu, .menu, popover, popover.background {
  background-color: #171C24; color: #E5E7EB; border: 1px solid #394250;
  border-radius: 10px; padding: 5px;
}
menuitem { border-radius: 5px; padding: 6px 10px; }
menuitem:hover { background-color: __SOFT__; color: #E5E7EB; }
menuitem:disabled { color: #748091; }
separator { background-color: #303641; min-height: 1px; min-width: 1px; }
check, radio {
  background-image: none; background-color: #0B0E13;
  border: 1px solid #647083; color: #050608; min-width: 17px; min-height: 17px;
}
check { border-radius: 5px; }
radio { border-radius: 50%; }
check:checked, check:indeterminate, radio:checked {
  background-color: __ACCENT__; border-color: __ACCENT__; color: #050608;
}
switch { background-color: #343D49; border: 1px solid #536070; border-radius: 16px; }
switch:checked { background-color: __ACCENT__; border-color: __ACCENT__; }
switch slider { background-image: none; background-color: #E5E7EB; border: none; border-radius: 50%; box-shadow: 0 1px 2px #050608; }
switch:checked slider { background-color: #050608; }
scale trough, progressbar trough, levelbar trough {
  background-color: #303641; border: none; border-radius: 6px; min-height: 5px;
}
scale highlight, progressbar progress, levelbar block.filled {
  background-image: none; background-color: __ACCENT__; border: none; border-radius: 6px;
}
scale slider {
  background-image: none; background-color: #E5E7EB; border: 2px solid __ACCENT__;
  box-shadow: none; min-width: 15px; min-height: 15px;
}
scrollbar { background-color: transparent; border: none; }
scrollbar slider { min-width: 6px; min-height: 6px; border-radius: 4px; background-color: #465263; border: 2px solid transparent; }
scrollbar slider:hover { background-color: #69798F; }
tooltip, tooltip.background { background-color: #202733; color: #E5E7EB; border: 1px solid #465263; border-radius: 6px; }
tooltip label { color: #E5E7EB; padding: 3px; }
dialog .dialog-action-box { padding: 12px; }
.osd { background-color: #171C24; color: #E5E7EB; border-radius: 10px; }
decoration { border-radius: 10px 10px 0 0; border: 1px solid #394250; box-shadow: 0 8px 26px rgba(0,0,0,.45); }
.maximized decoration, .fullscreen decoration { border-radius: 0; border: none; box-shadow: none; }
label:link, link, button:link { color: __ACCENT__; }
label:visited, button:visited { color: __MUTED__; }

/* Adwaita states that outrank the rules above: it paints its blue as a background image or with a
 * selector that names the position, so each of those is answered here in the same form.
 * Found by rendering gtk3-widget-factory with this theme (build 1.3, B3). */
check:checked, check:indeterminate, radio:checked, radio:indeterminate,
check:checked:hover, check:indeterminate:hover, radio:checked:hover, radio:indeterminate:hover,
check:checked:active, radio:checked:active, check:checked:backdrop, check:indeterminate:backdrop,
radio:checked:backdrop, radio:indeterminate:backdrop,
treeview.view check:checked, treeview.view check:indeterminate, treeview.view radio:checked,
treeview.view check:selected:checked, treeview.view radio:selected:checked {
  background-image: none; background-color: __ACCENT__; border-color: __ACCENT__; color: #050608;
  box-shadow: none;
}
check:hover, radio:hover, check:active, radio:active, check:backdrop, radio:backdrop,
treeview.view check, treeview.view radio { background-image: none; box-shadow: none; }
check:disabled, radio:disabled { background-image: none; background-color: #13171D; border-color: #343D49; }
check:checked:disabled, check:indeterminate:disabled, radio:checked:disabled, radio:indeterminate:disabled {
  background-image: none; background-color: __SOFT__; border-color: __SOFT__; color: __MUTED__;
}
notebook > header.top > tabs > tab:checked { box-shadow: inset 0 -3px __ACCENT__; }
notebook > header.bottom > tabs > tab:checked { box-shadow: inset 0 3px __ACCENT__; }
notebook > header.left > tabs > tab:checked { box-shadow: inset -3px 0 __ACCENT__; }
notebook > header.right > tabs > tab:checked { box-shadow: inset 3px 0 __ACCENT__; }
notebook > header.top > tabs > tab:hover, notebook > header.bottom > tabs > tab:hover,
notebook > header.left > tabs > tab:hover, notebook > header.right > tabs > tab:hover { box-shadow: none; }
notebook > header.left > tabs > tab, notebook > header.right > tabs > tab { border-radius: 0; }
notebook > stack:not(:only-child) { background-color: #121317; }
entry:focus, spinbutton:focus:not(.vertical), spinbutton.vertical:focus, combobox entry:focus {
  border-color: __ACCENT__; box-shadow: inset 0 0 0 1px __ACCENT__;
}
spinbutton entry, spinbutton:not(.vertical) entry { box-shadow: none; border: none; }
spinbutton button { border-radius: 0; }
textview, textview text, textview.view text, .view text, textview border {
  background-color: #0B0E13; color: #E5E7EB;
}
calendar { background-color: #0B0E13; color: #E5E7EB; border: 1px solid #303641; }
calendar:selected { background-color: __ACCENT__; color: #050608; border-radius: 4px; }
calendar.header { border-color: #303641; }
calendar:indeterminate, calendar:disabled { color: #748091; }
button.link, button.link > label, button.link:hover > label, *:link { color: __ACCENT__; }
button.link:visited > label, *:visited { color: __MUTED__; }
toolbar, .toolbar, .inline-toolbar, actionbar > revealer > box, statusbar, menubar, .menubar {
  background-color: #101319; border-color: #303641; color: #E5E7EB;
}
frame > border, .frame { border-color: #303641; }
stackswitcher button:checked { background-color: __SOFT__; border-color: __ACCENT__; }
'''

SHELL_CSS = r'''/* THE BLACK AGENCY — __TITLE__ optional GNOME Shell styling.
 * GNOME Shell CSS is version-sensitive. These assets are staged for review;
 * the live Zorin 17/18 shell and lock screen were not exercised at build time.
 * Requires the existing User Themes extension; never enable it automatically.
 * GDM is not modified. No global or persistent system files are replaced.
 */
stage { font-family: "DejaVu Sans", sans-serif; font-size: 10.5pt; color: #E5E7EB; }
#panel { background-color: rgba(5,6,8,.96); height: 32px; box-shadow: inset 0 -1px rgba(255,255,255,.08); }
#panel .panel-button { -natural-hpadding: 12px; -minimum-hpadding: 8px; color: #D9DEE7; border-radius: 7px; }
#panel .panel-button:hover { background-color: #252B35; }
#panel .panel-button:active, #panel .panel-button:checked { background-color: __SOFT__; box-shadow: inset 0 -2px __ACCENT__; }
#panel .panel-status-menu-box { spacing: 5px; }
#panel .clock-display .clock { border-radius: 7px; padding: 3px 10px; }
.popup-menu { min-width: 220px; color: #E5E7EB; }
.popup-menu-content { background-color: #131820; border: 1px solid #394250; border-radius: 14px; padding: 8px; box-shadow: 0 8px 24px rgba(0,0,0,.35); }
.popup-menu-item { padding: 9px 11px; spacing: 9px; border-radius: 8px; }
.popup-menu-item:focus, .popup-menu-item:hover, .popup-menu-item:selected { background-color: #252D38; }
.popup-menu-item:active { background-color: __SOFT__; color: #E5E7EB; }
.popup-menu-item:insensitive { color: #748091; }
.popup-separator-menu-item .popup-separator-menu-item-separator { height: 1px; background-color: #303641; }
.popup-sub-menu { background-color: #0E1218; border-radius: 8px; }
.quick-settings { padding: 18px; border-radius: 18px; background-color: #131820; border: 1px solid #394250; }
.quick-settings-grid { spacing-rows: 10px; spacing-columns: 10px; }
.quick-toggle { border-radius: 11px; min-height: 44px; background-color: #252D38; color: #E5E7EB; }
.quick-toggle:hover { background-color: #343F4D; }
.quick-toggle:checked { background-color: __ACCENT__; color: #050608; }
.quick-toggle:checked:hover { background-color: __ACCENT__; }
.quick-toggle-menu { background-color: #1B222C; border-radius: 12px; }
.quick-toggle-menu .header { padding: 12px; }
.quick-toggle-menu .title { font-weight: bold; }
.quick-toggle-menu .subtitle { color: #9CA8B8; }
.slider { -barlevel-height: 4px; -slider-handle-radius: 7px; -barlevel-background-color: #394250; -barlevel-active-background-color: __ACCENT__; -barlevel-overdrive-color: #FFBD66; color: #E5E7EB; }
.toggle-switch { width: 44px; height: 24px; background-color: #394250; border-radius: 12px; }
.toggle-switch:checked { background-color: __ACCENT__; }
.modal-dialog { background-color: #131820; color: #E5E7EB; border: 1px solid #465263; border-radius: 18px; padding: 28px; box-shadow: 0 12px 36px rgba(0,0,0,.4); }
.modal-dialog-linked-button { background-color: #252D38; border-radius: 8px; padding: 12px; color: #E5E7EB; }
.modal-dialog-linked-button:hover { background-color: #343F4D; }
.modal-dialog-linked-button:focus, .modal-dialog-linked-button:default { background-color: __ACCENT__; color: #050608; }
StEntry { background-color: #0B0E13; color: #E5E7EB; border: 1px solid #536070; border-radius: 9px; padding: 9px 12px; selection-background-color: __ACCENT__; selected-color: #050608; caret-color: __ACCENT__; }
StEntry:focus { border-color: __ACCENT__; }
.search-entry { width: 320px; border-radius: 15px; padding: 12px 16px; }
.search-section-content { border-radius: 15px; background-color: rgba(18,19,23,.95); border: 1px solid #394250; }
.search-section { spacing: 14px; }
.search-section .search-section-separator { height: 1px; background-color: #394250; }
.list-search-result { border-radius: 10px; padding: 12px; }
.list-search-result:hover, .list-search-result:focus { background-color: __SOFT__; }
.search-provider-icon { padding: 16px; }
.app-well-app .overview-icon, .show-apps .overview-icon { border-radius: 14px; padding: 10px; }
.app-well-app:hover .overview-icon, .app-well-app:focus .overview-icon, .show-apps:hover .overview-icon { background-color: rgba(255,255,255,.09); }
.app-well-app-running-dot { background-color: __ACCENT__; width: 17px; height: 3px; border-radius: 2px; }
.app-folder { background-color: rgba(255,255,255,.06); border-radius: 16px; }
.app-folder-dialog { background-color: #131820; border: 1px solid #394250; border-radius: 22px; }
#dash { margin: 12px; }
.dash-background { background-color: rgba(12,16,22,.94); border: 1px solid #394250; border-radius: 20px; padding: 8px; }
.dash-item-container { padding: 4px; }
.dash-label { background-color: #202733; color: #E5E7EB; padding: 7px 11px; border-radius: 7px; }
.workspace-thumbnail-indicator { border: 2px solid __ACCENT__; border-radius: 5px; }
.workspace-thumbnails { spacing: 10px; }
.window-caption { background-color: #131820; border: 1px solid #394250; border-radius: 8px; padding: 6px 12px; }
.window-close { background-color: #FF1744; color: #FFFFFF; border-radius: 18px; width: 30px; height: 30px; }
.message-list { width: 32em; }
.message { background-color: #1B222C; border: 1px solid #394250; border-radius: 12px; margin: 4px; }
.message:hover { background-color: #252D38; }
.message-title { font-weight: bold; color: #E5E7EB; }
.message-secondary-bin { color: #9CA8B8; }
.message-body { color: #CED5E0; }
.notification-banner { border-radius: 13px; background-color: #131820; border: 1px solid #465263; }
.calendar { padding: 12px; background-color: #131820; border-radius: 12px; }
.calendar-day-base { border-radius: 9px; padding: 7px; }
.calendar-day-base:hover { background-color: #252D38; }
.calendar-today { background-color: __ACCENT__; color: #050608; font-weight: bold; }
.calendar-day-heading { color: #9CA8B8; }
.datemenu-today-button { border-radius: 10px; padding: 10px; }
.datemenu-today-button:hover { background-color: #252D38; }
.osd-window { background-color: rgba(19,24,32,.96); border: 1px solid #465263; border-radius: 18px; padding: 22px; color: #E5E7EB; }
.switcher-list { background-color: #131820; border: 1px solid #465263; border-radius: 16px; padding: 16px; }
.switcher-list .item-box { border-radius: 12px; padding: 10px; }
.switcher-list .item-box:selected { background-color: __SOFT__; box-shadow: inset 0 0 0 2px __ACCENT__; }
.switcher-list .item-box:hover { background-color: #252D38; }
.screenshot-ui-panel { background-color: #131820; border: 1px solid #465263; border-radius: 18px; padding: 18px; }
.screenshot-ui-type-button { border-radius: 10px; }
.screenshot-ui-type-button:checked { background-color: __ACCENT__; color: #050608; }
.screen-shield-background { background-color: #050608; }
.unlock-dialog-clock { color: #E5E7EB; }
.unlock-dialog-clock-time { font-weight: 300; }
.unlock-dialog-clock-date { color: #CED5E0; }
'''


GTK4_CSS = r'''/* TBA __TITLE__ colours for native GTK 4 and libadwaita widgets. */
@import url("resource:///org/gtk/libgtk/theme/Default-dark/gtk.css");
@define-color accent_bg_color __ACCENT__;
@define-color accent_color __ACCENT__;
@define-color accent_fg_color #050608;
@define-color window_bg_color #050608;
@define-color window_fg_color #E5E7EB;
@define-color view_bg_color #0B0E13;
@define-color view_fg_color #E5E7EB;
@define-color headerbar_bg_color #121317;
@define-color headerbar_fg_color #E5E7EB;
@define-color success_color #75D6A2;
@define-color success_bg_color #75D6A2;
@define-color success_fg_color #050608;
selection, row:selected { background-color: @accent_bg_color; color: @accent_fg_color; }
button.suggested-action { background-color: @accent_bg_color; color: @accent_fg_color; }
entry:focus-within, button:focus-visible { outline-color: @accent_color; }

/* Plain GTK 4 (not libadwaita) does not read the named colours above: its Default theme paints the
 * accent itself. These rules put the profile colours on the widgets that showed Adwaita blue when
 * gtk4-widget-factory was rendered with this theme (build 1.3, B4). */
window, .background { background-color: #121317; color: #E5E7EB; }
headerbar { background-color: #101319; background-image: none; border-color: #303641; box-shadow: inset 0 -1px #252C36; }
.view, textview, textview > text, listview, columnview, treeview.view { background-color: #0B0E13; color: #E5E7EB; }
button { background-image: none; background-color: #1B2029; color: #E5E7EB; border-color: #343D49; box-shadow: none; }
button:hover { background-color: #252D38; }
button:checked, button:active, stackswitcher button:checked { background-color: __SOFT__; border-color: __ACCENT__; }
button.suggested-action { background-color: __ACCENT__; color: #050608; border-color: __ACCENT__; }
entry, spinbutton, dropdown > button, combobox > box > button { background-color: #0B0E13; background-image: none; border-color: #394250; }
entry:focus-within, spinbutton:focus-within { outline-color: __ACCENT__; border-color: __ACCENT__; }
entry > text > selection, text > selection, selection, label > selection { background-color: __ACCENT__; color: #050608; }
checkbutton > check, checkbutton > radio, check, radio { background-image: none; background-color: #0B0E13; border: 1px solid #647083; color: #050608; }
checkbutton > check:checked, checkbutton > check:indeterminate, checkbutton > radio:checked, checkbutton > radio:indeterminate,
check:checked, check:indeterminate, radio:checked, radio:indeterminate,
treeview.view check:checked, treeview.view radio:checked, columnview check:checked {
  background-image: none; background-color: __ACCENT__; border-color: __ACCENT__; color: #050608;
}
switch { background-color: #343D49; background-image: none; }
switch:checked { background-color: __ACCENT__; background-image: none; }
switch > slider { background-color: #E5E7EB; background-image: none; }
scale > trough, progressbar > trough, levelbar > trough { background-color: #303641; }
scale > trough > highlight, progressbar > trough > progress, levelbar > trough > block.filled {
  background-image: none; background-color: __ACCENT__; border-color: __ACCENT__;
}
scale > trough > slider { background-color: #E5E7EB; border: 2px solid __ACCENT__; }
notebook > header { background-color: #101319; border-color: #303641; }
notebook > header > tabs > tab:checked { box-shadow: none; }
notebook > header.top > tabs > tab:checked { box-shadow: inset 0 -3px __ACCENT__; }
notebook > header.bottom > tabs > tab:checked { box-shadow: inset 0 3px __ACCENT__; }
notebook > header.left > tabs > tab:checked { box-shadow: inset -3px 0 __ACCENT__; }
notebook > header.right > tabs > tab:checked { box-shadow: inset 3px 0 __ACCENT__; }
notebook > stack, notebook > stack:not(:only-child) { background-color: #121317; }
text > selection:focus-within, entry > text > selection:focus-within, selection:focus-within,
textview > text > selection:focus-within { background-color: __ACCENT__; color: #050608; }
entry:disabled, spinbutton:disabled, button:disabled { background-color: #13171D; border-color: #252C35; color: #748091; }
row:selected, listview > row:selected, columnview row:selected, treeview.view:selected { background-color: __SOFT__; color: #E5E7EB; }
/* Files' icon grid took its selection from Default-dark (#15539e). */
gridview > child:selected, flowbox > flowboxchild:selected, iconview:selected { background-color: __SOFT__; color: #E5E7EB; }
calendar { background-color: #0B0E13; color: #E5E7EB; }
calendar > grid > label.day-number:selected { background-color: __ACCENT__; color: #050608; }
link, button.link, button.link > label, *:link { color: __ACCENT__; }
*:visited { color: __MUTED__; }
popover > contents, menu, tooltip { background-color: #171C24; color: #E5E7EB; border-color: #394250; }
frame, .frame, separator { border-color: #303641; }
/* Found on pages 2 and 3: the keyboard focus ring, the header bar's checked page button, and the
 * Adwaita grey of lists and toolbars. */
*:focus:focus-visible, button:focus:focus-visible, headerbar stackswitcher button:focus:focus-visible,
row:focus:focus-visible, tab:focus:focus-visible, switch:focus:focus-visible { outline-color: __ACCENT__; }
headerbar stackswitcher button:checked, headerbar button:checked, headerbar button.toggle:checked {
  background-image: none; background-color: __SOFT__; border-color: __ACCENT__;
}
list, listbox { background-color: #0B0E13; color: #E5E7EB; border-color: #303641; }
list > row:selected, listbox > row:selected { background-color: __SOFT__; }
.sidebar, stacksidebar, stacksidebar list, .toolbar, toolbar, actionbar > revealer > box, searchbar > revealer > box, statusbar {
  background-image: none; background-color: #101319; color: #E5E7EB; border-color: #303641;
}
'''


def render_tokens(template, p):
    return (template.replace("__TITLE__", p["title"]).replace("__ACCENT__", p["accent"])
            .replace("__SOFT__", p["soft"]).replace("__MUTED__", p["muted"])
            .replace("#050608", p.get("canvas", BG))
            .replace("#75D6A2", p.get("status", TOKENS["colors"]["success"])))


GTK2_RC = """style "tba-default" {
    bg[NORMAL] = "#121317"
    bg[PRELIGHT] = "__SOFT__"
    bg[ACTIVE] = "__SOFT__"
    bg[SELECTED] = "__ACCENT__"
    fg[NORMAL] = "#E5E7EB"
    fg[SELECTED] = "#101010"
    fg[INSENSITIVE] = "__MUTED__"
    base[NORMAL] = "#050608"
    base[SELECTED] = "__ACCENT__"
    text[NORMAL] = "#E5E7EB"
    text[SELECTED] = "#101010"
}
class "GtkWidget" style "tba-default"
"""


def build_themes():
    for key, p in PROFILES.items():
        name = p.get("theme", f"TBA-{p['title']}")
        write(f"themes/{name}/gtk-2.0/gtkrc", render_tokens(GTK2_RC, p))
        write(f"themes/{name}/gtk-3.0/gtk.css", render_tokens(GTK_CSS,p))
        write(f"themes/{name}/gtk-3.0/gtk-dark.css", '@import url("gtk.css");\n')
        write(f"themes/{name}/gnome-shell/gnome-shell.css", render_tokens(SHELL_CSS,p))
        gtk4 = render_tokens(GTK4_CSS, p)
        for filename in ("gtk.css", "gtk-dark.css"):
            write(f"themes/{name}/gtk-4.0/{filename}", gtk4)
        write(f"themes/{name}/gtk-4.0/.libadwaita", "")
        write(f"themes/{name}/index.theme", f"""[Desktop Entry]
Type=X-GNOME-Metatheme
Name={name}
Comment=THE BLACK AGENCY {p['title']} companion theme
Encoding=UTF-8

[X-GNOME-Metatheme]
GtkTheme={name}
IconTheme={name}
CursorTheme={name}
""")
    write("themes/README.md", """# Theme coverage and boundaries

## GTK 3

Each GTK 3 theme imports the embedded Adwaita dark CSS and overrides the colour,
surface, spacing, focus, and widget treatment. This provides a complete widget
base. The build environment has GTK 3.24; the generated CSS is parser-checked.
Actual Zorin applications still need a visual check after activation. GTK 3
theming is optional in the installer.

## GTK 4 / libadwaita

Themes include GTK 4 palettes and the native Zorin libadwaita opt-in marker.
Select an application theme in Zorin Appearance. Containerized applications
can continue to use their bundled themes. Target-image visual validation is pending.

## GNOME Shell

The shell stylesheet is an **optional, version-sensitive theme prototype**.
It covers common panel, menu, quick-settings, overview, dash, notification,
calendar, and dialog selectors. It has not been exercised in a live Zorin shell.
Use only with an already installed and enabled User Themes extension. Shell
selectors and layout extensions vary with Zorin release. Do not activate the
stylesheet on a workstation you cannot restore from another session.

GDM's system login screen, bootloader, Plymouth, extensions, and Zorin's paid
layouts are not replaced. Use Zorin Appearance to pick an available layout.
""")


def palette(p):
    return ["#151920", "#FF526F", p.get("status", TOKENS["colors"]["success"]), "#FFBD66", "#82B7FF", "#C49BFF", p["accent"], "#D2D8E2",
            "#687487", "#FF8197", "#A5E8C3", "#FFD59C", "#AACFFF", "#DBC0FF", "#A9FAFF", "#F5F7FA"]


def build_terminal():
    for key,p in PROFILES.items():
        canvas = p.get("canvas", BG)
        data={"name":f"TBA {p['title']}","foreground":TEXT,"background":canvas,"cursor":p["accent"],"palette":palette(p)}
        write(f"terminal/gnome-terminal-{key}.json", json.dumps(data,indent=2)+"\n")
        kitty = f"# TBA {p['title']} — include this file explicitly from kitty.conf\nforeground {TEXT}\nbackground {canvas}\ncursor {p['accent']}\ncursor_text_color {canvas}\nselection_foreground {canvas}\nselection_background {p['accent']}\nbackground_opacity 1.0\nwindow_padding_width 14\nurl_color {p['accent']}\n"
        kitty += "".join(f"color{i} {c}\n" for i,c in enumerate(palette(p)))
        write(f"terminal/kitty-{key}.conf", kitty)
        foot = f"# TBA {p['title']} — optional colour profile\n[colors]\nforeground={TEXT[1:]}\nbackground={canvas[1:]}\nselection-foreground={canvas[1:]}\nselection-background={p['accent'][1:]}\n"
        foot += "".join(f"regular{i}={c[1:]}\n" for i,c in enumerate(palette(p)[:8]))
        foot += "".join(f"bright{i}={c[1:]}\n" for i,c in enumerate(palette(p)[8:]))
        write(f"terminal/foot-{key}.ini",foot)
        starship = f'''# TBA {p['title']} optional Starship preset. No shell startup file is modified.
add_newline = true
format = "[┌─ ](fg:{p['accent']})$directory$git_branch$git_status$python$nodejs$rust$cmd_duration$line_break[└─ ](fg:{p['accent']})$character"

[directory]
style = "bold fg:{TEXT}"
truncation_length = 3
truncate_to_repo = true
read_only = " RO"

[git_branch]
symbol = "git:"
style = "fg:{p['accent']}"
format = " [$symbol$branch]($style)"

[git_status]
style = "fg:#FFBD66"
format = "([ $all_status$ahead_behind]($style)) "

[python]
symbol = "py:"
style = "fg:#75D6A2"

[nodejs]
symbol = "node:"
style = "fg:#75D6A2"

[rust]
symbol = "rs:"
style = "fg:#FFBD66"

[cmd_duration]
min_time = 2000
format = " [$duration](fg:#9CA8B8)"

[character]
success_symbol = "[>](bold fg:{p['accent']})"
error_symbol = "[>](bold fg:#FF6B81)"
'''
        write(f"terminal/starship-{key}.toml",starship)
    write("terminal/README.md", """# Terminal profiles

`gnome-terminal-*.json` has this schema: `name`, `foreground`, `background`,
`cursor`, and `palette` (16 ANSI RGB hex colours). It is input for the optional
installer integration, not a file GNOME Terminal imports directly.

Kitty files can be included from an existing `kitty.conf`. Foot INI colour
sections can be copied into an existing profile. Starship TOML files are
optional and require Starship to be installed separately. They use plain text
language labels and avoid a Nerd Font dependency. Preview them with a temporary
`STARSHIP_CONFIG` variable before choosing a permanent configuration. Existing
shell startup files are not touched by this package.

The terminal colour design uses opaque surfaces for predictable contrast.
Bright cyan is deliberately not used for all body text.
""")


def tone(filename, seconds, notes, volume=.075):
    rate = 44100
    count = int(seconds*rate)
    out = array("h")
    for i in range(count):
        t=i/rate
        sample=0.0
        for start,duration,frequency,gain in notes:
            u=t-start
            if 0 <= u < duration:
                attack = min(1.0,u/.02)
                release = max(0.0,1.0-u/duration)**1.7
                sample += gain*attack*release*(math.sin(2*math.pi*frequency*u)+.15*math.sin(4*math.pi*frequency*u))
        value = int(max(-.95,min(.95,sample*volume*3.6))*32767)
        out.extend([value,value])
    if sys.byteorder != "little": out.byteswap()
    target=ROOT/f"sounds/TBA/stereo/{filename}.wav"
    target.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(target),"wb") as wav:
        wav.setnchannels(2);wav.setsampwidth(2);wav.setframerate(rate);wav.writeframes(out.tobytes())


def build_sounds():
    write("sounds/TBA/index.theme", "[Sound Theme]\nName=THE BLACK AGENCY\nComment=Quiet original TBA desktop cues\nInherits=freedesktop\nDirectories=stereo\n\n[stereo]\nOutputProfile=stereo\n")
    tone("desktop-login",1.3,[(0,.8,220,.6),(.12,.8,330,.45),(.26,.9,440,.4)])
    tone("desktop-logout",.9,[(0,.65,440,.5),(.15,.6,330,.45),(.28,.55,220,.4)])
    tone("message-new-instant",.65,[(0,.45,660,.6),(.12,.4,880,.4)],.055)
    tone("complete",.8,[(0,.5,392,.5),(.12,.6,523.25,.45)],.06)
    tone("dialog-information",.7,[(0,.5,523.25,.55),(.1,.5,659.25,.3)],.055)
    tone("dialog-warning",.85,[(0,.3,330,.6),(.35,.4,293.66,.55)],.06)
    # Short system events, 0.4 s at most: rising pairs for "on/added", falling pairs for "off/removed".
    tone("dialog-error",.4,[(0,.16,220,.6),(.18,.2,196,.6)],.06)
    tone("bell",.25,[(0,.22,880,.6)],.055)
    tone("screen-capture",.2,[(0,.06,1320,.5),(.07,.1,990,.4)],.09)
    tone("camera-shutter",.18,[(0,.05,1568,.5),(.06,.08,1174.66,.45)],.09)
    tone("power-plug",.35,[(0,.15,330,.5),(.12,.2,440,.45)],.055)
    tone("power-unplug",.35,[(0,.15,440,.5),(.12,.2,330,.45)],.055)
    tone("battery-low",.4,[(0,.14,392,.55),(.2,.18,311.13,.55)],.06)
    tone("battery-caution",.4,[(0,.1,392,.55),(.13,.1,392,.5),(.26,.13,293.66,.55)],.06)
    tone("device-added",.3,[(0,.12,523.25,.5),(.1,.18,783.99,.4)],.055)
    tone("device-removed",.3,[(0,.12,783.99,.5),(.1,.18,523.25,.4)],.055)
    tone("trash-empty",.4,[(0,.3,196,.5),(.05,.3,147,.4)],.055)
    tone("audio-volume-change",.12,[(0,.1,660,.5)],.075)
    write("sounds/README.md", """# Optional TBA sound theme

Eighteen original synthesized PCM WAV cues: login, logout, instant message,
completion, information, warning and error, and twelve short system events
(bell, screen capture, camera shutter, power plug and unplug, battery low and
caution, device added and removed, trash, volume change). Each is 44.1 kHz, 16-bit stereo with
smooth attacks/releases and a deliberately quiet digital peak. System and
speaker gain still determine the audible level.

The installer only activates this theme when explicitly requested. Event names
follow the freedesktop sound naming scheme; applications may use their own
sounds or ignore a system theme. A login/logout cue is included as an asset;
no startup service is installed to force playback. No narration or samples from
third-party recordings are included.
""")


CURSORS = {
 "left_ptr": '<path d="M12 8v43l11-11 9 19 9-4-10-19h17Z"/>',
 "hand2": '<path d="M22 34V16a4 4 0 0 1 8 0v16-5a4 4 0 0 1 8 0v5-2a4 4 0 0 1 8 0v5-2a4 4 0 0 1 8 0v13l-8 13H26L13 43a5 5 0 0 1 7-7l2 2Z"/>',
 "xterm": '<path d="M22 9h20M32 9v46M22 55h20" fill="none" stroke-width="5"/>',
 "crosshair": '<path d="M32 6v18M32 40v18M6 32h18M40 32h18" fill="none" stroke-width="4"/><circle cx="32" cy="32" r="4"/>',
 "wait": '<circle cx="32" cy="32" r="20" fill="none" stroke-width="5" opacity=".4"/><path d="M32 12a20 20 0 0 1 20 20" fill="none" stroke-width="5"/><path d="M32 20v13l9 5" fill="none" stroke-width="3"/>',
 "progress": '<path d="M9 6v36l9-9 8 16 7-4-8-15h14Z"/><circle cx="46" cy="47" r="12" fill="#101319"/><path d="M46 35a12 12 0 0 1 12 12" fill="none" stroke-width="4"/>',
 "not-allowed": '<circle cx="32" cy="32" r="21" fill="none" stroke-width="5"/><path d="m17 17 30 30" fill="none" stroke-width="5"/>',
 "move": '<path d="M32 5 23 17h6v12H17v-6L5 32l12 9v-6h12v12h-6l9 12 9-12h-6V35h12v6l12-9-12-9v6H35V17h6Z"/>',
 "ew-resize": '<path d="M5 32 20 20v8h24v-8l15 12-15 12v-8H20v8Z"/>',
 "ns-resize": '<path d="M32 5 20 20h8v24h-8l12 15 12-15h-8V20h8Z"/>',
 "nwse-resize": '<path d="M10 10h23l-7 7 21 21 7-7v23H31l7-7-21-21-7 7Z"/>',
 "nesw-resize": '<path d="M54 10H31l7 7-21 21-7-7v23h23l-7-7 21-21 7 7Z"/>',
 "zoom-in": '<circle cx="27" cy="26" r="16" fill="none" stroke-width="5"/><path d="m39 39 16 16M18 26h18M27 17v18" fill="none" stroke-width="5"/>',
 "zoom-out": '<circle cx="27" cy="26" r="16" fill="none" stroke-width="5"/><path d="m39 39 16 16M18 26h18" fill="none" stroke-width="5"/>',
 # the small pointer of "progress" with a badge at the lower right
 "help": '<path d="M9 6v36l9-9 8 16 7-4-8-15h14Z"/><path d="M40 41a7 7 0 1 1 10 6q-3 2-3 5" fill="none" stroke-width="4"/><circle cx="47" cy="58" r="2.5"/>',
 "context-menu": '<path d="M9 6v36l9-9 8 16 7-4-8-15h14Z"/><path d="M40 37h18M40 46h18M40 55h18" fill="none" stroke-width="4"/>',
 "copy": '<path d="M9 6v36l9-9 8 16 7-4-8-15h14Z"/><path d="M48 36v20M38 46h20" fill="none" stroke-width="5"/>',
 "alias": '<path d="M9 6v36l9-9 8 16 7-4-8-15h14Z"/><path d="M39 56q0-13 15-13m-6-7 7 7-7 7" fill="none" stroke-width="4"/>',
 "cell": '<path d="M26 8h12v18h18v12H38v18H26V38H8V26h18Z"/>',
 "vertical-text": '<path d="M9 22v20M9 32h46M55 22v20" fill="none" stroke-width="5"/>',
}
# "wait" turns: the arc is redrawn at each step, ring and hands stay put.
WAIT_FRAMES = 12
WAIT_DELAY_MS = 70
WAIT_ARC = '<path d="M32 12a20 20 0 0 1 20 20" fill="none" stroke-width="5"/>'
POINTER_HOTSPOT = {"progress", "help", "context-menu", "copy", "alias"}


def cursor_hotspot(name):
    if name == "left_ptr": return (12, 8)
    if name == "hand2": return (26, 13)
    return (9, 6) if name in POINTER_HOTSPOT else (32, 32)
CURSOR_ALIASES = {
 "left_ptr":["default","arrow","top_left_arrow","left-arrow"],
 "hand2":["pointer","hand","pointing_hand","link"],
 "xterm":["text","ibeam"], "crosshair":["cross"],
 "wait":["watch"],"progress":["left_ptr_watch","half-busy"],
 "not-allowed":["forbidden","crossed_circle","dnd-no-drop","no-drop"],
 "move":["fleur","all-scroll","grab","grabbing","closedhand","openhand"],
 "ew-resize":["sb_h_double_arrow","h_double_arrow","size_hor","col-resize","e-resize","w-resize","right_side","left_side"],
 "ns-resize":["sb_v_double_arrow","v_double_arrow","size_ver","row-resize","n-resize","s-resize","top_side","bottom_side"],
 "nwse-resize":["size_fdiag","bottom_right_corner","top_left_corner"],
 "nesw-resize":["size_bdiag","bottom_left_corner","top_right_corner"],
 "help":["question_arrow","whats_this","left_ptr_help"],
 "copy":["dnd-copy"], "alias":["dnd-link"], "cell":["plus"],
}


def build_cursor_sources():
    for key,p in PROFILES.items():
        theme = p.get("theme", f"TBA-{p['title']}")
        frames = {f"wait-{i:02d}": CURSORS["wait"].replace(WAIT_ARC, f'<g transform="rotate({i*360//WAIT_FRAMES} 32 32)">{WAIT_ARC}</g>')
                  for i in range(WAIT_FRAMES)}
        for name,drawing in {**CURSORS, **frames}.items():
            # A wide outer outline keeps the pointer visible on light and dark UI.
            outlined=re.sub(r'stroke-width="(\d+)"',lambda m:f'stroke-width="{int(m.group(1))+3}"',drawing)
            group=f'<g fill="{TEXT}" stroke="{BG}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round">{outlined}</g><g fill="{p["accent"]}" stroke="{p["accent"]}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round">{drawing}</g>'
            write(f"icons/{theme}/cursor-source/{name}.svg", svg(group,64,64,f"TBA {p['title']} {name} cursor"))


def png_export(source: Path, output: Path, width: int):
    output.parent.mkdir(parents=True,exist_ok=True)
    if shutil.which("inkscape"):
        cmd = ["inkscape", str(source), "--export-type=png", f"--export-filename={output}", f"--export-width={width}"]
    else:
        cmd = ["rsvg-convert", "--width", str(width), "--keep-aspect-ratio", "--output", str(output), str(source)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError(f"SVG render failed for {source.name}: {proc.stderr[-500:]}")


def xcursor(image_paths, output: Path, hotspot, delay_ms=0):
    """Write an Xcursor file with every size; several images make an animation at delay_ms per frame."""
    from PIL import Image
    if isinstance(image_paths, (str, Path)): image_paths=[image_paths]
    sizes=[24,32,48,64]
    chunks=[]   # (size, bytes); frames of one size must follow each other
    for size in sizes:
        for image_path in image_paths:
            im=Image.open(image_path).convert("RGBA")
            image=im.resize((size,size),getattr(Image,"Resampling",Image).LANCZOS)
            pixels=[]
            data=image.get_flattened_data() if hasattr(image,"get_flattened_data") else image.getdata()
            for r,g,b,a in data:
                r=(r*a+127)//255;g=(g*a+127)//255;b=(b*a+127)//255
                pixels.append((a<<24)|(r<<16)|(g<<8)|b)
            xhot=min(size-1,round(hotspot[0]*size/64)); yhot=min(size-1,round(hotspot[1]*size/64))
            header=struct.pack("<9I",36,0xfffd0002,size,1,size,size,xhot,yhot,delay_ms)
            chunks.append((size,header+struct.pack(f"<{len(pixels)}I",*pixels)))
    position=16+12*len(chunks)
    toc=[]
    for size,chunk in chunks:
        toc.append(struct.pack("<3I",0xfffd0002,size,position));position+=len(chunk)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_bytes(struct.pack("<4I",0x72756358,16,0x00010000,len(chunks))+b"".join(toc)+b"".join(c for _,c in chunks))


def build_symbolic():
    """Outline the symbolic sources into symbolic/.

    GTK recolours a symbolic icon by forcing a fill on every path, so a stroke drawing turns into
    a solid blob. Inkscape converts the strokes to filled outlines; the result is the same for
    every profile, so it is made once and copied.
    """
    if not shutil.which("inkscape"):
        raise RuntimeError("Inkscape is required to outline the symbolic icons.")
    themes = [ROOT / "icons" / p.get("theme", f"TBA-{p['title']}") for p in PROFILES.values()]
    first = themes[0]
    for source in sorted((first / "symbolic-source").rglob("*.svg")):
        relative = source.relative_to(first / "symbolic-source")
        target = first / "symbolic" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        actions = f"select-all:all;object-stroke-to-path;export-filename:{target};export-plain-svg;export-do"
        proc = subprocess.run(["inkscape", f"--actions={actions}", str(source)], capture_output=True, text=True)
        if proc.returncode or not target.is_file():
            raise RuntimeError(f"Outlining failed for {source.name}: {proc.stderr[-300:]}")
        for theme in themes[1:]:
            if (theme / "symbolic-source" / relative).read_bytes() != source.read_bytes():
                raise RuntimeError(f"Symbolic source differs between profiles: {relative}")
            (theme / "symbolic" / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(target, theme / "symbolic" / relative)


def build_rasters_and_cursors():
    if not (shutil.which("inkscape") or shutil.which("rsvg-convert")):
        raise RuntimeError("Inkscape or rsvg-convert is required for PNG/Xcursor export.")
    import PIL  # noqa: F401
    for key,p in PROFILES.items():
        for name,width in [("mark",512),("lockup",1320),("wordmark",1520),("avatar",512)]:
            png_export(ROOT/f"branding/{key}/{name}.svg",ROOT/f"branding/{key}/{name}-{width}.png",width)
        png_export(ROOT/f"branding/{key}/icon-catalogue.svg",ROOT/f"branding/{key}/icon-catalogue.png",1200)
        for name in CURSORS:
            folder=ROOT / "icons" / p.get("theme", f"TBA-{p['title']}")
            png=folder/f"cursor-source/{name}.png"
            png_export(folder/f"cursor-source/{name}.svg",png,128)
            images=png
            if name=="wait":
                images=[folder/f"cursor-source/wait-{i:02d}.png" for i in range(WAIT_FRAMES)]
                for image in images: png_export(image.with_suffix(".svg"),image,128)
            xcursor(images,folder/f"cursors/{name}",cursor_hotspot(name),WAIT_DELAY_MS if name=="wait" else 0)
            for alias in CURSOR_ALIASES.get(name,[]):
                shutil.copyfile(folder/f"cursors/{name}",folder/f"cursors/{alias}")
        png_export(ROOT/f"boot/{key}/splash.svg",ROOT/f"boot/{key}/splash-1920.png",1920)
        png_export(ROOT/f"boot/{key}/boot-mark.svg",ROOT/f"boot/{key}/boot-mark-256.png",256)
    for layer, width in (("background", 1920), ("boot-wordmark", 400)):
        src = ROOT / "boot/void-black" / (layer + ".svg")
        png_export(src, src.with_suffix(".png"), width)


def build_boot(wordmark=None):
    for key,p in PROFILES.items():
        a=p["accent"]
        body=f'''<rect width="1920" height="1080" fill="{BG}"/>
          <g transform="translate(856,322) scale(.8125)">{mark(a)}</g>
          <text x="960" y="601" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="28" letter-spacing="7" fill="{TEXT}">THE BLACK AGENCY</text>
          <rect x="900" y="649" width="120" height="2" rx="1" fill="#252C36"/>
          <rect x="900" y="649" width="46" height="2" rx="1" fill="{a}"/>
          <text x="960" y="977" text-anchor="middle" font-family="DejaVu Sans Mono,monospace" font-size="12" letter-spacing="4" fill="#7D899B">PERSONAL DESKTOP EDITION</text>'''
        if key == "void-black":
            label = escape(wordmark or p["wordmark"])
            word = (f'<text x="200" y="54" text-anchor="middle" font-family="JetBrains Mono,DejaVu Sans Mono,monospace" '
                    f'font-size="42" font-weight="700" fill="{TEXT}">{label}</text>')
            background = f'<rect width="1920" height="1080" fill="{p["canvas"]}"/>'
            write("boot/void-black/background.svg", svg(background, 1920, 1080))
            write("boot/void-black/boot-wordmark.svg", svg(word, 400, 72))
            body = (background + f'<g transform="translate(832,357)">{mark(a)}</g>'
                    + f'<g transform="translate(760,625)">{word}</g>')
        write(f"boot/{key}/splash.svg",svg(body,1920,1080,f"TBA {p['title']} boot composition — static design asset"))
        write(f"boot/{key}/boot-mark.svg",svg(mark(a),256,256,f"TBA {p['title']} boot emblem"))
    write("boot/README.md", """# Boot branding artwork — staged only

These are **static design assets**, not an installed or tested boot theme.
Every profile includes a 1920×1080 splash composition and a transparent 256 px
emblem. The small progress line in the composition is a visual design sample;
it is not an actual boot progress indicator.

No GRUB configuration, initramfs, Plymouth scripts, GDM resources, Secure Boot
settings, or password-entry handlers are modified. Those paths depend on your
installed Zorin release, encryption setup, firmware, display scaling, and
existing boot theme. A follow-up installation on the actual device must keep
text/error visibility, escape-key fallback, and disk-encryption prompts intact,
and validate both boot and recovery before a boot theme can be called ready.

The ordinary desktop installer keeps these files only as artwork in the
user-local collection. It does not register or activate a boot theme.
""")


def validate_sources():
    counts={}
    try:
        import tomllib
    except ImportError:
        tomllib=None
    for folder in ["branding","icons","themes","terminal","sounds","boot"]:
        files=[p for p in (ROOT/folder).rglob("*") if p.is_file()]
        counts[folder]=len(files)
        for path in files:
            if path.suffix==".svg": ET.parse(path)
            elif path.suffix==".json": json.loads(path.read_text())
            elif path.suffix==".toml":
                if tomllib is not None: tomllib.loads(path.read_text())
            elif path.suffix==".wav":
                with wave.open(str(path),"rb") as wav:
                    assert wav.getnchannels()==2 and wav.getsampwidth()==2 and wav.getframerate()==44100
    print(json.dumps({"asset_counts":counts,"distinct_pictograms":len(GLYPHS),"profiles":list(PROFILES),"validation":"SVG XML, JSON, WAV headers passed","toml_validation":"passed" if tomllib is not None else "skipped; needs Python 3.11+ tomllib"},indent=2))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vectors-only",action="store_true",help="Skip PNG and Xcursor render/export")
    ap.add_argument("--wordmark", help="Override the Void Black boot wordmark, e.g. WEZZCORE")
    args=ap.parse_args()
    build_branding();build_icons();build_themes();build_terminal();build_sounds();build_cursor_sources();build_boot(args.wordmark)
    if not args.vectors_only: build_rasters_and_cursors(); build_symbolic()
    validate_sources()


if __name__=="__main__":
    main()
