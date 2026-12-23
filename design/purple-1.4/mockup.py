#!/usr/bin/env python3
"""TBA OS 1.4 'Purple' style mock-ups (three layout variants) -> design/purple-1.4/out/*.{html,png}.

Mock-ups for choosing a direction, not GNOME screenshots. Colours come from assets/cipher/tokens.json
(purple palette). PNGs need Node + Playwright: python3 design/purple-1.4/mockup.py
"""
import json, pathlib, subprocess, shutil

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
tok = json.loads((ROOT / "assets/cipher/tokens.json").read_text())
P = dict(tok["palettes"]["redline"]); P.update(tok["palettes"]["purple"])
POST = {k: v for k, v in tok["posture"].items()}
WALL = ROOT / "assets/cipher/generated/wallpapers/cipher-purple-16x10.png"

MENU = {
    "Govern": ["OpenSCAP policies", "Lynis baseline report", "TBA posture report"],
    "Identify": ["nmap / Zenmap", "arp-scan", "Lynis audit", "OpenSCAP scan"],
    "Protect": ["Firewall (gufw)", "fail2ban status", "AppArmor profiles", "ClamAV scan", "USBGuard"],
    "Detect": ["Suricata (local IDS)", "Wazuh agent", "YARA scan", "Sigma rules", "rkhunter"],
    "Respond": ["Wireshark", "CyberChef", "Volatility 3", "Velociraptor client"],
    "Recover": ["Timeshift", "restic backups", "TestDisk / PhotoRec"],
}
SOC = ["Wazuh dashboard", "Velociraptor server", "Suricata + Zeek sensor"]

VARIANTS = {
    "a-console": ("A // Console", "Volle bovenbalk zoals Kali: menu links, werkruimtes, systeemvak rechts. Rustig en zakelijk."),
    "b-float": ("B // Float", "Zwevende bovenbalk en zwevend dock, ruimere afronding. Moderner, meer lucht."),
    "c-classic": ("C // Classic", "Taakbalk onderaan met startmenu, zoals nu in Zorin. Vertrouwd voor nieuwe gebruikers."),
}


def chip(kind, label):
    c = POST[kind]
    return f'<span class="chip" style="color:{c["fg"]};background:{c["bg"]};border-color:{c["fg"]}55"><i style="background:{c["fg"]}"></i>{label}</span>'


def menu_html():
    cats = "".join(
        f'<div class="cat{" on" if k == "Detect" else ""}"><b>{k[0]}</b>{k}<em>{len(v)}</em></div>' for k, v in MENU.items())
    tools = "".join(f'<div class="tool">{t}</div>' for t in MENU["Detect"])
    soc = "".join(f'<div class="tool soc">{t}<small>ZBOOK</small></div>' for t in SOC)
    return f'''<div class="menu">
  <div class="search">Zoek apps en tools…</div>
  <div class="cols"><div class="cats"><div class="lbl">TBA // DEFEND · NIST CSF 2.0</div>{cats}
    <div class="sep"></div><div class="cat"><b>·</b>Kantoor</div><div class="cat"><b>·</b>Internet</div><div class="cat"><b>·</b>Systeem</div></div>
  <div class="tools"><div class="lbl">DETECT · OP DEZE WERKPLEK</div>{tools}<div class="lbl" style="margin-top:14px">SOC-STACK</div>{soc}</div></div>
  <div class="foot"><span>wes@probook-i5</span><span>⏻</span></div></div>'''


TERM = '''<div class="win term"><div class="tb"><span>Terminal — ~/cases/2026-12-22</span><span class="wc"><i></i><i></i><i class="x"></i></span></div>
<pre><span class="d">┌──(</span><span class="u">wes㉿probook-i5</span><span class="d">)-[</span><span class="p">~/cases/2026-12-22</span><span class="d">]-[</span><span class="a">DETECT</span><span class="d">]</span>
<span class="d">└─</span><span class="u">$</span> sudo suricata-update &amp;&amp; tba defend status
<span class="m">  » 48 211 rules loaded · 3 disabled</span>
  govern    <span class="ok">■ ok</span>        openscap profile: cis-l1 (92%)
  identify  <span class="ok">■ ok</span>        last nmap sweep 08:14
  protect   <span class="ap">■ review</span>    usbguard: 1 device waiting
  detect    <span class="ok">■ ok</span>        wazuh-agent → zbook:1514
  respond   <span class="un">■ idle</span>      no open cases
  recover   <span class="ok">■ ok</span>        restic snapshot 02:00
<span class="d">┌──(</span><span class="u">wes㉿probook-i5</span><span class="d">)-[</span><span class="p">~/cases/2026-12-22</span><span class="d">]</span>
<span class="d">└─</span><span class="u">$</span> <span class="cur"> </span></pre></div>'''


def app_html():
    rows = [("vps3", chip("active", "ACTIVE")), ("probook-i5", "selected"), ("rasp4b", chip("unknown", "OFFLINE")),
            ("zbook · SOC", chip("approval", "REVIEW"))]
    lis = "".join(f'<div class="li{" sel" if r == "selected" else ""}"><span>{n}</span>{"<span>deze machine</span>" if r == "selected" else r}</div>' for n, r in rows)
    return f'''<div class="win app"><div class="tb"><span>TBA // Defend</span><span class="wc"><i></i><i></i><i class="x"></i></span></div>
<div class="body"><div class="row"><div class="en">zoek host of alert_</div><div class="btn">Annuleer</div><div class="btn s">Scan starten</div></div>
<div class="row"><span class="sw on"></span>IDS live<span class="sw"></span>Auto-quarantaine<span style="flex:1"></span><div class="btn danger">Isoleer host</div></div>
<div class="list">{lis}</div></div></div>'''


CSS = '''*{box-sizing:border-box;margin:0;padding:0}
body{width:1920px;height:1080px;overflow:hidden;font:15px/1.35 Inter,sans-serif;color:$core;
 background:$canvas url('$wall') center/cover;position:relative}
h,.bar,.lbl,.tb,.cat,.btn{font-family:'Chakra Petch',sans-serif}
.bar{position:absolute;display:flex;align-items:center;gap:6px;padding:0 10px;height:38px;background:$canvas;border:1px solid $line;z-index:5;font-size:14px;letter-spacing:.04em}
.bar .logo{background:$accent;color:$on_accent;font-weight:700;padding:5px 12px;border-radius:4px}
.bar .ws{display:flex;gap:4px}.bar .ws i{width:22px;height:8px;border-radius:4px;background:$line_2}.bar .ws i.on{background:$accent;width:34px}
.bar .tk{padding:5px 12px;border-radius:4px;color:$muted}.bar .tk.on{background:$dim;color:$core;box-shadow:inset 0 -2px $accent}
.bar .clock{position:absolute;left:50%;transform:translateX(-50%);font-family:'JetBrains Mono';font-size:13px}
.bar .tray{margin-left:auto;display:flex;gap:14px;color:$muted;font-family:'JetBrains Mono';font-size:12px}.bar .tray b{color:$active}
.menu{position:absolute;width:640px;background:$surface;border:1px solid $line_2;border-radius:8px;z-index:6;box-shadow:0 0 0 1px $accent22,0 0 24px $accent22}
.menu .search{margin:14px;padding:10px 12px;border:1px solid $accent;border-radius:4px;color:$muted;background:$canvas;box-shadow:0 0 0 3px $accent33}
.cols{display:flex;border-top:1px solid $line}.cats{width:250px;border-right:1px solid $line;padding:8px}.tools{flex:1;padding:8px}
.lbl{font-size:11px;letter-spacing:.14em;color:$faint;padding:8px 10px 6px}
.cat{display:flex;align-items:center;gap:10px;padding:8px 10px;border-radius:4px;font-size:15px}
.cat b{width:22px;height:22px;display:grid;place-items:center;border:1px solid $line_2;border-radius:4px;font-size:12px;color:$accent_hi}
.cat em{margin-left:auto;font-style:normal;color:$faint;font-size:12px}
.cat.on{background:$dim;box-shadow:inset 2px 0 $accent}.cat.on b{background:$accent;color:$on_accent;border-color:$accent}
.tool{padding:8px 10px;border-radius:4px;display:flex;justify-content:space-between}.tool:first-of-type{background:$surface_2}
.tool small{font-family:'JetBrains Mono';font-size:10px;color:$accent_hi;border:1px solid $accent55;border-radius:3px;padding:1px 5px}
.sep{height:1px;background:$line;margin:8px 4px}
.foot{display:flex;justify-content:space-between;padding:10px 16px;border-top:1px solid $line;color:$muted;font-family:'JetBrains Mono';font-size:12px}
.win{position:absolute;background:$surface;border:1px solid $line_2;border-radius:8px;overflow:hidden}
.tb{height:38px;display:flex;align-items:center;justify-content:space-between;padding:0 12px;border-bottom:1px solid $line;background:$canvas;font-size:13px;letter-spacing:.06em;color:$muted}
.wc{display:flex;gap:8px}.wc i{width:12px;height:12px;border-radius:50%;background:$line_2}.wc i.x{background:$accent}
.term pre{padding:14px 16px;font:14px/1.55 'JetBrains Mono',monospace;color:$core;background:$canvas;height:100%}
.term .d{color:$accent}.term .u{color:$accent_hi;font-weight:700}.term .p{color:$core}.term .a{color:$active}.term .m{color:$faint}
.term .ok{color:$active}.term .ap{color:$approval}.term .un{color:$unknown}.cur{background:$accent_hi}
.body{padding:16px;display:flex;flex-direction:column;gap:14px}.row{display:flex;gap:10px;align-items:center}
.en{flex:1;padding:9px 12px;border:1px solid $accent;border-radius:4px;background:$canvas;box-shadow:0 0 0 3px $accent33}
.btn{padding:9px 16px;border:1px solid $line_2;border-radius:4px;font-weight:600}.btn.s{background:$accent;border-color:$accent;color:$on_accent}
.btn.danger{color:$alert;border-color:$alert77}
.sw{width:40px;height:22px;border-radius:11px;background:$line_2;position:relative;margin-left:8px}.sw::after{content:'';position:absolute;left:3px;top:3px;width:16px;height:16px;border-radius:50%;background:$core}
.sw.on{background:$accent}.sw.on::after{left:21px}
.list{border:1px solid $line;border-radius:6px;overflow:hidden}.li{display:flex;justify-content:space-between;align-items:center;padding:10px 12px;border-bottom:1px solid $line}
.li.sel{background:$accent;color:$on_accent;font-weight:600}
.chip{font:11px 'JetBrains Mono';letter-spacing:.08em;padding:3px 8px;border:1px solid;border-radius:3px;display:inline-flex;gap:6px;align-items:center}.chip i{width:6px;height:6px}
.note{position:absolute;width:400px;background:$surface;border:1px solid $line_2;border-radius:8px;padding:12px 14px;display:flex;gap:12px;z-index:6}
.note .ic{width:36px;height:36px;border-radius:6px;background:$approval_bg;border:1px solid $approval;color:$approval;display:grid;place-items:center;font-weight:700}
.note b{font-family:'Chakra Petch';letter-spacing:.05em}.note p{color:$muted;font-size:13px}
.dock{position:absolute;display:flex;gap:8px;padding:8px;background:$canvas;border:1px solid $line;z-index:5}
.dock span{width:44px;height:44px;border:1px solid $line_2;border-radius:8px;background:$surface;display:grid;place-items:center;color:$accent_hi;font:700 14px 'Chakra Petch'}
.dock span.r{box-shadow:inset 0 -3px $accent}
.cap{position:absolute;left:28px;bottom:70px;z-index:4}
.cap h{display:block;font-size:44px;font-weight:700;letter-spacing:.08em}.cap p{color:$muted;max-width:420px;display:inline-block}
.mk{position:absolute;left:0;right:0;bottom:10px;text-align:center;font:11px 'JetBrains Mono';letter-spacing:.2em;color:$faint;z-index:3}
'''

LAYOUT = {
    "a-console": '''<div class="bar" style="top:0;left:0;right:0;border-width:0 0 1px">
  <span class="logo">TBA</span><span class="ws"><i class="on"></i><i></i><i></i><i></i></span><span class="tk on">Terminal</span><span class="tk">TBA // Defend</span><span class="tk">Obsidian</span>
  <span class="clock">DI 22 DEC 14:05</span><span class="tray"><span>IDS <b>●</b></span><span>WAZUH <b>●</b></span><span>VPN ●</span><span>◐ 82%</span></span></div>
  <div style="position:absolute;top:44px;left:8px">MENU</div>
  <div class="note" style="top:48px;right:12px"><div class="ic">!</div><div><b>USBGUARD</b><p>Onbekend USB-apparaat geblokkeerd. Review in TBA // Defend.</p></div></div>
  <div style="position:absolute;left:690px;top:120px;width:860px;height:430px">TERM</div>
  <div style="position:absolute;left:820px;top:590px;width:700px;height:400px">APP</div>''',
    "b-float": '''<div class="bar" style="top:10px;left:10px;right:10px;border-radius:10px">
  <span class="logo">TBA</span><span class="ws"><i class="on"></i><i></i><i></i></span><span class="tk on">Terminal</span><span class="tk">TBA // Defend</span>
  <span class="clock">DI 22 DEC 14:05</span><span class="tray"><span>IDS <b>●</b></span><span>WAZUH <b>●</b></span><span>◐ 82%</span></span></div>
  <div style="position:absolute;top:58px;left:10px">MENU</div>
  <div class="note" style="top:58px;right:10px"><div class="ic">!</div><div><b>USBGUARD</b><p>Onbekend USB-apparaat geblokkeerd. Review in TBA // Defend.</p></div></div>
  <div style="position:absolute;left:700px;top:150px;width:840px;height:420px">TERM</div>
  <div style="position:absolute;left:860px;top:560px;width:660px;height:400px">APP</div>
  <div class="dock" style="bottom:34px;left:50%;transform:translateX(-50%);border-radius:14px"><span class="r">&gt;_</span><span class="r">D</span><span>O</span><span>F</span><span>C</span><span>W</span></div>''',
    "c-classic": '''<div class="bar" style="bottom:0;left:0;right:0;height:46px;border-width:1px 0 0">
  <span class="logo">TBA</span><span class="tk on">&gt;_ Terminal</span><span class="tk on">TBA // Defend</span><span class="tk">Obsidian</span><span class="tk">Bestanden</span>
  <span class="tray"><span>IDS <b>●</b></span><span>WAZUH <b>●</b></span><span>◐ 82%</span><span style="color:#E7E4F2">14:05<br>22-12</span></span></div>
  <div style="position:absolute;bottom:52px;left:8px">MENU</div>
  <div class="note" style="bottom:60px;right:12px"><div class="ic">!</div><div><b>USBGUARD</b><p>Onbekend USB-apparaat geblokkeerd. Review in TBA // Defend.</p></div></div>
  <div style="position:absolute;left:700px;top:40px;width:840px;height:420px">TERM</div>
  <div style="position:absolute;left:760px;top:490px;width:660px;height:400px">APP</div>''',
}


def page(key):
    title, desc = VARIANTS[key]
    vals = dict(P, wall=WALL.as_uri(), **{k: v["fg"] for k, v in POST.items()}, **{k + "_bg": v["bg"] for k, v in POST.items()})
    css = CSS
    for k in sorted(vals, key=len, reverse=True):
        css = css.replace("$" + k, vals[k])
    body = LAYOUT[key]
    body = body.replace('<div style="position:absolute;top:44px;left:8px">MENU</div>', f'<div style="position:absolute;top:44px;left:8px">{menu_html()}</div>')
    body = body.replace(">MENU</div>", f">{menu_html()}</div>")
    body = body.replace(">TERM</div>", ">" + TERM.replace('class="win term"', 'class="win term" style="position:relative;width:100%;height:100%"') + "</div>")
    body = body.replace(">APP</div>", ">" + app_html().replace('class="win app"', 'class="win app" style="position:relative;width:100%;height:100%"') + "</div>")
    body = body.replace('<div class="menu">', '<div class="menu" style="position:relative">')
    cap = f'<div class="cap" style="{"left:auto;right:28px;bottom:auto;top:480px;text-align:right" if key == "c-classic" else ""}"><h>{title}</h><p>{desc}</p></div>'
    return f'<!doctype html><meta charset="utf-8"><style>{css}</style><body>{body}{cap}<div class="mk" style="{"bottom:56px" if key=="c-classic" else ""}">MOCK-UP · TBA OS 1.4 PURPLE · GEEN SCREENSHOT · VOORBEELDDATA</div></body>'


def main():
    OUT.mkdir(exist_ok=True)
    files = []
    for key in VARIANTS:
        f = OUT / f"purple-{key}.html"
        f.write_text(page(key))
        files.append(str(f))
    if shutil.which("node"):
        js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
for(const f of process.argv.slice(1)){await p.goto('file://'+f);await p.waitForTimeout(300);await p.screenshot({path:f.replace(/\\.html$/,'.png')});}await b.close();})();"""
        subprocess.run(["node", "-e", js, *files], check=True)
    print("mock-ups:", OUT)


if __name__ == "__main__":
    main()
