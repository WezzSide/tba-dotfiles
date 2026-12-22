#!/usr/bin/env python3
"""TBA // Cipher for Android (Pixel 10 Pro, stock and unrooted) -> generated/android/.

  wallpapers/<palette>/cipher-<palette>-{home,lock}-1280x2856.png   Pixel 10 Pro native size (6.3", 1280 x 2856)
  icons/<palette>/<glyph>.svg + png/<glyph>-432.png                  phone icon set, same tile as icons.py
  iconpack/                                                          res/ tree for android-iconpack.sh (APK)
  preview/phone-<palette>.png                                        home + lock mock-up (not a screenshot)

Pixel Launcher cannot load icon packs (Android 16, Dec 2026), so the icons ship as an icon pack APK for a
third-party launcher (Lawnchair) and as plain PNGs. Glyphs are original TBA drawings of what the app does
(handset, envelope, pin), never the apps' own logos.
Run after build.py: python3 assets/cipher/android.py && assets/cipher/android-iconpack.sh
"""
import base64, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402
import icons  # noqa: E402

W, H = 1280, 2856
OUT = build.DIST / "android"
SW = icons.SW

# glyph -> launcher components it covers (package/activity). Unlisted or renamed apps can still be given any
# icon by hand from the launcher's icon picker. Entries marked "?" in COMPONENTS.md were not checked on a device.
COMPONENTS = {
    "phone": ["com.google.android.dialer/com.google.android.dialer.extensions.GoogleDialtactsActivity"],
    "messages": ["com.google.android.apps.messaging/com.google.android.apps.messaging.ui.ConversationListActivity"],
    "secure-chat": ["org.thoughtcrime.securesms/org.thoughtcrime.securesms.RoutingActivity",
                    "com.whatsapp/com.whatsapp.Main", "org.telegram.messenger/org.telegram.ui.LaunchActivity"],
    "browser": ["com.android.chrome/com.google.android.apps.chrome.Main",
                "org.mozilla.firefox/org.mozilla.fenix.HomeActivity"],
    "camera": ["com.google.android.GoogleCamera/com.android.camera.CameraLauncher"],
    "photos": ["com.google.android.apps.photos/com.google.android.apps.photos.home.HomeActivity"],
    "mail": ["com.google.android.gm/com.google.android.gm.ConversationListActivityGmail"],
    "maps": ["com.google.android.apps.maps/com.google.android.maps.MapsActivity"],
    "settings": ["com.android.settings/com.android.settings.Settings"],
    "store": ["com.android.vending/com.android.vending.AssetBrowserActivity"],
    "clock": ["com.google.android.deskclock/com.android.deskclock.DeskClock"],
    "calendar": ["com.google.android.calendar/com.android.calendar.AllInOneCalendarActivity"],
    "contacts": ["com.google.android.contacts/com.android.contacts.activities.PeopleActivity"],
    "files": ["com.google.android.apps.nbu.files/com.google.android.apps.nbu.files.home.HomeActivity",
              "com.google.android.documentsui/com.android.documentsui.LauncherActivity"],
    "calculator": ["com.google.android.calculator/com.android.calculator2.Calculator"],
    "obsidian": ["md.obsidian/md.obsidian.MainActivity"],
    "terminal": ["com.termux/com.termux.app.TermuxActivity"],
    "claude": ["com.anthropic.claude/com.anthropic.claude.mainactivity.MainActivity"],
    "mesh": ["com.tailscale.ipn/com.tailscale.ipn.MainActivity"],
    "music": ["com.google.android.apps.youtube.music/com.google.android.apps.youtube.music.activities.MusicActivity",
              "com.spotify.music/com.spotify.music.MainActivity"],
    "video": ["com.google.android.youtube/com.google.android.youtube.app.honeycomb.Shell$HomeActivity"],
    "authenticator": ["com.google.android.apps.authenticator2/com.google.android.apps.authenticator.AuthenticatorActivity"],
    "wallet": ["com.google.android.apps.walletnfcrel/com.google.commerce.tapandpay.android.wallet.WalletActivity"],
}
VERIFIED = {"phone", "messages", "browser", "camera", "photos", "mail", "maps", "settings", "store", "clock",
            "calendar", "contacts", "calculator"}  # long-stable AOSP/Google component names


def phone_glyphs(p):
    c, a = p["core"], p["accent"]
    s = f'fill="none" stroke="{c}" stroke-width="{SW}" stroke-linejoin="miter" stroke-linecap="square"'
    t = f'fill="none" stroke="{c}" stroke-width="7" stroke-linecap="square"'
    desk = icons.glyphs(p)
    g = {
        # angular handset, accent signal bars
        "phone": f'''<path d="M76 72H108L118 108L100 122L134 156L148 138L184 148V182H150L76 108Z" {s}/>
<path d="M146 92V104M162 80V104M178 68V104" stroke="{a}" stroke-width="9"/>''',
        # square speech block with a cut tail, accent text rule
        "messages": f'''<path d="M62 70H194V162H116L86 190V162H62Z" {s}/>
<rect x="88" y="106" width="56" height="12" fill="{a}"/><path d="M88 132H168" {t}/>''',
        # message block with a shackle: the private-messenger glyph
        "secure-chat": f'''<path d="M62 92H194V176H116L86 202V176H62Z" {s}/>
<path d="M108 92V62H148V92" {s}/><rect x="120" y="122" width="16" height="26" fill="{a}"/>''',
        # octagonal globe, meridian lines, accent equator
        "browser": f'''<path d="M106 60H150L196 106V150L150 196H106L60 150V106Z" {s}/>
<path d="M128 62V194M100 70L92 128L100 186M156 70L164 128L156 186" {t}/>
<path d="M66 128H190" stroke="{a}" stroke-width="10"/>''',
        # body with a raised viewfinder, square lens, accent flash
        "camera": f'''<path d="M60 94H96L108 76H148L160 94H196V184H60Z" {s}/>
<rect x="104" y="114" width="48" height="48" {s} transform="rotate(45 128 138)"/>
<rect x="170" y="108" width="14" height="10" fill="{a}"/>''',
        # frame, ridge line, accent sun
        "photos": f'''<rect x="62" y="70" width="132" height="116" {s}/>
<path d="M70 172L108 122L134 150L150 134L188 172" {t}/><rect x="150" y="90" width="22" height="22" fill="{a}"/>''',
        # envelope, accent seal on the flap
        "mail": f'''<rect x="60" y="78" width="136" height="100" {s}/>
<path d="M64 84L128 136L192 84" {t}/><rect x="119" y="127" width="18" height="18" fill="{a}" transform="rotate(45 128 136)"/>''',
        # angular marker, accent core
        "maps": f'''<path d="M128 200L86 142V94L110 64H146L170 94V142Z" {s}/><rect x="114" y="92" width="28" height="28" fill="{a}"/>''',
        # octagon with eight teeth, accent hub
        "settings": f'''<path d="M110 76H146L180 110V146L146 180H110L76 146V110Z" {s}/>
<path d="M128 52V72M128 184V204M52 128H72M184 128H204M74 74L88 88M168 168L182 182M182 74L168 88M88 168L74 182" stroke="{c}" stroke-width="12"/>
<rect x="116" y="116" width="24" height="24" fill="{a}"/>''',
        # square bag, accent tag
        "store": f'''<path d="M70 98H186V196H70Z" {s}/><path d="M104 98V70H152V98" {s}/>
<path d="M116 128L148 148L116 168Z" fill="{a}"/>''',
        # octagonal dial, hands, accent seconds
        "clock": f'''<path d="M106 58H150L198 106V150L150 198H106L58 150V106Z" {s}/>
<path d="M128 84V128H160" {s}/><path d="M128 128L104 168" stroke="{a}" stroke-width="7"/>''',
        # sheet with rings, accent day
        "calendar": f'''<rect x="64" y="76" width="128" height="114" {s}/><path d="M64 110H192" {t}/>
<path d="M98 60V88M158 60V88" stroke="{c}" stroke-width="10"/><rect x="138" y="140" width="30" height="30" fill="{a}"/>''',
        # square head, shoulders, accent badge line
        "contacts": f'''<rect x="104" y="62" width="48" height="48" {s}/><path d="M72 196V160L96 136H160L184 160V196" {s}/>
<rect x="110" y="166" width="36" height="10" fill="{a}"/>''',
        # keypad body, accent equals key
        "calculator": f'''<rect x="74" y="56" width="108" height="144" {s}/><rect x="92" y="76" width="72" height="26" fill="none" stroke="{c}" stroke-width="7"/>
<path d="M96 126H108M124 126H136M96 150H108M124 150H136M96 174H108M124 174H136" stroke="{c}" stroke-width="10"/>
<rect x="148" y="120" width="16" height="60" fill="{a}"/>''',
        # four nodes around a hub: the mesh-network glyph (VPN / tailnet)
        "mesh": f'''<path d="M84 84L128 128L172 84M84 172L128 128L172 172M84 84V172M172 84V172" {t}/>
<g fill="{c}"><rect x="66" y="66" width="36" height="36"/><rect x="154" y="66" width="36" height="36"/>
<rect x="66" y="154" width="36" height="36"/><rect x="154" y="154" width="36" height="36"/></g>
<rect x="114" y="114" width="28" height="28" fill="{a}" transform="rotate(45 128 128)"/>''',
        # square-headed note pair, accent beam
        "music": f'''<path d="M96 178V82L172 66V162" {s}/><rect x="68" y="160" width="36" height="30" fill="{c}"/>
<rect x="144" y="144" width="36" height="30" fill="{c}"/><path d="M100 98L168 84" stroke="{a}" stroke-width="12"/>''',
        # screen with an accent play wedge
        "video": f'''<rect x="58" y="76" width="140" height="104" {s}/><path d="M112 102L156 128L112 154Z" fill="{a}"/>
<path d="M90 198H166" {t}/>''',
        # shield, accent keyhole
        "authenticator": f'''<path d="M128 56L188 78V128L128 200L68 128V78Z" {s}/>
<rect x="118" y="98" width="20" height="20" fill="{a}"/><rect x="123" y="116" width="10" height="34" fill="{a}"/>''',
        # card, accent chip stripe
        "wallet": f'''<rect x="56" y="82" width="144" height="96" {s}/><path d="M56 112H200" stroke="{c}" stroke-width="12"/>
<rect x="76" y="140" width="40" height="18" fill="{a}"/>''',
    }
    for k in ("files", "obsidian", "terminal", "claude"):
        g[k] = desk[k]
    return g


def wallpaper(p, kind):
    u = 1.6  # one structural line on a 495 ppi panel
    body = [build.grid(p, W, H, u)]
    disp, mono = p["font_display"], p["font_mono_fb"]
    m, L = 44 * u, 90 * u
    top = 170  # status bar + camera hole stay clean
    for cx, cy, sx, sy in ((m, top, 1, 1), (W - m, top, -1, 1), (m, H - 150, 1, -1), (W - m, H - 150, -1, -1)):
        body.append(f'<path d="M {cx + sx * L:.1f} {cy} L {cx:.1f} {cy} L {cx:.1f} {cy + sy * L:.1f}" fill="none" '
                    f'stroke="{p["line_2"]}" stroke-width="{u}"/>')
        body.append(f'<path d="M {cx + sx * 20 * u:.1f} {cy} L {cx:.1f} {cy} L {cx:.1f} {cy + sy * 20 * u:.1f}" '
                    f'fill="none" stroke="{p["accent"]}" stroke-width="{2 * u}"/>')
    if kind == "home":
        # icons fill the lower half, At a Glance sits top-left: seal in the clear band between them
        s = W * 0.50
        cx, cy = W / 2, H * 0.36
        body.append(build.cipher_rings(p, cx, cy, s, u))
        seal, _ = build.inner_svg(f"seal-{p['key']}.svg", cx - s / 2, cy - s / 2, s)
        body.append(seal)
        body.append(build.label(W - m - 24, top + 70, "TBA // INTERNAL", 26, p["faint"], disp, "end", 500))
        body.append(build.label(W - m - 24, top + 108, f"CIPHER  //  {p['pname'].upper()}", 22, p["faint"], disp, "end", 500))
    else:
        # Pixel lock clock is large and top-centre, notifications in the middle, the fingerprint area is
        # low-centre: small mark between notifications and fingerprint, wordmark under the clock zone.
        s = W * 0.26
        cx, cy = W / 2, H * 0.70
        body.append(build.cipher_rings(p, cx, cy, s, u, digest=False))
        seal, _ = build.inner_svg(f"seal-{p['key']}.svg", cx - s / 2, cy - s / 2, s)
        body.append(seal)
        body.append(build.label(cx, cy + s * 0.70 + 90, "THE BLACK AGENCY", 32, p["core"], disp, "middle"))
        body.append(build.label(cx, cy + s * 0.70 + 134, "TBA // OS  ·  CIPHER", 22, p["muted"], disp, "middle", 500))
        body.append(build.label(cx, H - 190, "SHA-256 " + build.TOK["digest"]["sha256"][:32], 18, p["faint"], mono,
                                "middle", 400, 0.08))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "\n".join(body) + "</svg>"


def b64(path):
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def preview(p, home_png, lock_png, icon_dir):
    """Two phones side by side. A mock-up of Lawnchair + the Pixel lock screen, not a screenshot."""
    sc = 0.36
    pw, ph = W * sc, H * sc
    gap, pad = 90, 70
    tw, th = pad * 2 + pw * 2 + gap, ph + pad * 2 + 70
    disp = p["font_display"]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{tw:.0f}" height="{th:.0f}">',
         f'<rect width="100%" height="100%" fill="#020304"/>',
         build.label(pad, 50, f"TBA // CIPHER  ·  PIXEL 10 PRO  ·  {p['pname'].upper()}", 20, p["muted"], disp)]
    for i, (img, kind) in enumerate(((home_png, "home"), (lock_png, "lock"))):
        x0, y0 = pad + i * (pw + gap), pad + 30
        o.append(f'<rect x="{x0 - 10}" y="{y0 - 10}" width="{pw + 20}" height="{ph + 20}" fill="#000" stroke="{p["line_2"]}" stroke-width="2"/>')
        o.append(f'<image x="{x0}" y="{y0}" width="{pw}" height="{ph}" xlink:href="{b64(img)}"/>')
        o.append(f'<circle cx="{x0 + pw / 2}" cy="{y0 + 22}" r="9" fill="#000"/>')
        o.append(build.label(x0 + 26, y0 + 30, "10:36", 15, p["core"], disp, weight=500, spacing=0.04))
        o.append(build.label(x0 + pw - 26, y0 + 30, "5G  84%", 13, p["core"], disp, "end", 500, 0.04))
        if kind == "home":
            o.append(build.label(x0 + 34, y0 + 100, "WED, DEC 10", 18, p["core"], disp, weight=500, spacing=0.06))
            o.append(build.label(x0 + 34, y0 + 124, "6°C  ·  NOMINAL", 13, p["muted"], disp, weight=500, spacing=0.06))
            rows = (("obsidian", "terminal", "claude", "mesh"), ("mail", "calendar", "maps", "authenticator"),
                    ("photos", "files", "settings", "store"), ("phone", "messages", "browser", "camera"))
            isz, colw = 66, pw / 4
            for r, row in enumerate(rows):
                yy = y0 + ph * 0.58 + r * 98 if r < 3 else y0 + ph - 150
                for ci, name in enumerate(row):
                    xx = x0 + colw * ci + (colw - isz) / 2
                    o.append(f'<image x="{xx:.1f}" y="{yy:.1f}" width="{isz}" height="{isz}" xlink:href="{b64(icon_dir / "png" / (name + "-432.png"))}"/>')
                    if r < 3:
                        o.append(build.label(xx + isz / 2, yy + isz + 16, name.upper(), 9, p["muted"], disp, "middle", 500, 0.08))
            sy = y0 + ph - 70
            o.append(f'<rect x="{x0 + 24}" y="{sy}" width="{pw - 48}" height="36" fill="{p["surface"]}" stroke="{p["line_2"]}" stroke-width="1.5"/>')
            o.append(f'<rect x="{x0 + 24}" y="{sy}" width="3" height="36" fill="{p["accent"]}"/>')
            o.append(build.label(x0 + 40, sy + 23, "SEARCH //", 12, p["faint"], disp, weight=500))
        else:
            o.append(build.label(x0 + pw / 2, y0 + 190, "10", 112, p["core"], disp, "middle", 500, 0.02))
            o.append(build.label(x0 + pw / 2, y0 + 300, "36", 112, p["accent"], disp, "middle", 500, 0.02))
            o.append(build.label(x0 + pw / 2, y0 + 340, "WED, DEC 10", 15, p["muted"], disp, "middle", 500, 0.08))
            o.append(f'<rect x="{x0 + 24}" y="{y0 + 380}" width="{pw - 48}" height="64" fill="{p["surface"]}" stroke="{p["line_2"]}" stroke-width="1.5"/>')
            o.append(f'<rect x="{x0 + 24}" y="{y0 + 380}" width="3" height="64" fill="{p["active"]}"/>')
            o.append(build.label(x0 + 40, y0 + 405, "TAILNET // ACTIVE", 12, p["active"], disp, weight=600, spacing=0.1))
            o.append(build.label(x0 + 40, y0 + 428, "vps3 console reachable", 12, p["muted"], disp, weight=400, spacing=0.02))
    o.append("</svg>")
    return "\n".join(o)


def iconpack_res(p_key, glyph_names):
    """res/ for the APK: drawables + appfilter (auto-apply) + drawable list (manual picker)."""
    root = OUT / "iconpack" / p_key
    res = root / "res"
    src = OUT / "icons" / p_key / "png"
    for n in glyph_names:
        build.write(res / "drawable-nodpi" / f"tba_{n.replace('-', '_')}.png", (src / f"{n}-432.png").read_bytes())
    items = []
    for n, comps in COMPONENTS.items():
        for comp in comps:
            items.append(f'  <item component="ComponentInfo{{{comp}}}" drawable="tba_{n.replace("-", "_")}"/>')
    appfilter = ('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n  <iconback img1=""/>\n  <scale factor="1.0"/>\n'
                 + "\n".join(items) + "\n</resources>\n")
    build.write(res / "xml" / "appfilter.xml", appfilter)
    build.write(root / "assets" / "appfilter.xml", appfilter)
    drawable = ('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n  <version>1</version>\n  <category title="TBA Cipher"/>\n'
                + "\n".join(f'  <item drawable="tba_{n.replace("-", "_")}"/>' for n in glyph_names) + "\n</resources>\n")
    build.write(res / "xml" / "drawable.xml", drawable)
    build.write(root / "assets" / "drawable.xml", drawable)
    build.write(res / "drawable-nodpi" / "ic_launcher.png", (src / "terminal-432.png").read_bytes())


def components_md():
    rows = ["# Icon -> app mapping (auto-applied by the icon pack)", "",
            "Unchecked rows (`?`) use component names from memory, not read off a Pixel 10 Pro. A row that does not",
            "match just leaves that app on its own icon: long-press it, Edit, and pick the TBA icon by hand.", "",
            "| Icon | Component | Checked |", "|---|---|---|"]
    for n, comps in COMPONENTS.items():
        for c in comps:
            rows.append(f"| {n} | `{c}` | {'yes (stable AOSP/Google name)' if n in VERIFIED else '?'} |")
    return "\n".join(rows) + "\n"


def main():
    for key in build.TOK["palettes"]:
        p = build.palette(key)
        wdir = OUT / "wallpapers" / key
        for kind in ("home", "lock"):
            build.png(wallpaper(p, kind), wdir / f"cipher-{key}-{kind}-1280x2856.png")
        idir = OUT / "icons" / key
        g = phone_glyphs(p)
        for name, glyph in g.items():
            svg = icons.tile(p, glyph)
            build.write(idir / f"{name}.svg", svg)
            build.png(svg, idir / "png" / f"{name}-432.png", 432)
        iconpack_res(key, sorted(g))
        build.png(preview(p, wdir / f"cipher-{key}-home-1280x2856.png", wdir / f"cipher-{key}-lock-1280x2856.png", idir),
                  OUT / "preview" / f"phone-{key}.png")
        print("android", key, len(g), "icons")
    build.write(OUT / "COMPONENTS.md", components_md())
    sheet(build.palette("redline"))


def sheet(p):
    """All icons of the default palette on one sheet, at launcher size and at 48 px."""
    names = sorted(phone_glyphs(p))
    cols, cell = 6, 200
    rows = (len(names) + cols - 1) // cols
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{cols * cell + 80}" height="{rows * cell + 110}">',
         '<rect width="100%" height="100%" fill="#020304"/>',
         build.label(40, 50, f"TBA // CIPHER  ·  ANDROID ICONS  ·  {p['pname'].upper()}  ·  {len(names)}", 20, p["muted"], p["font_display"])]
    for i, n in enumerate(names):
        x, y = 40 + (i % cols) * cell, 80 + (i // cols) * cell
        href = b64(OUT / "icons" / p["key"] / "png" / f"{n}-432.png")
        o.append(f'<image x="{x + 20}" y="{y}" width="128" height="128" xlink:href="{href}"/>')
        o.append(f'<image x="{x + 156}" y="{y + 80}" width="40" height="40" xlink:href="{href}"/>')
        o.append(build.label(x + 84, y + 158, n.upper(), 13, p["muted"], p["font_display"], "middle", 500, 0.1))
    o.append("</svg>")
    build.png("\n".join(o), OUT / "preview" / f"icons-{p['key']}.png")


if __name__ == "__main__":
    main()
