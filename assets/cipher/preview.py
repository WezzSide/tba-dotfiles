#!/usr/bin/env python3
"""Mock-up previews of the Cipher desktop (one per palette) -> generated/preview/desktop-<palette>.png.

This is an HTML mock-up drawn with the same tokens as the generated CSS, for review only: it is not a
screenshot of GNOME Shell. Run after build.py. PNGs need Node + Playwright; the HTML files open in any browser.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402

OUT = build.DIST / "preview"
PAGE = """<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;border-radius:0}
body{width:1920px;height:1080px;overflow:hidden;font:600 15px '$font_ui';color:$core;
 background:$canvas url('$wall') center/cover}
.bar{position:absolute;top:0;left:0;right:0;height:32px;background:$canvas;border-bottom:1px solid $line;
 display:flex;align-items:center;justify-content:space-between;padding:0 6px}
.bar .b{padding:5px 12px;border:1px solid transparent}
.bar .on{background:$dim;border-color:$accent;box-shadow:inset 0 -2px $accent}
.clock{font-family:'$font_mono_fb';letter-spacing:1px}
.panel{position:absolute;background:$surface;border:1px solid $line_2;padding:16px}
.qs{top:40px;right:8px;width:380px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}
.t{background:$surface_2;border:1px solid $line;padding:12px 14px;font-size:14px}
.t.c{background:$accent;border-color:$accent;color:$on_accent}
.t small{display:block;font-weight:500;opacity:.75;font-size:12px}
.sl{display:flex;align-items:center;gap:12px;margin:12px 0}
.sl i{flex:1;height:2px;background:$line_2;position:relative}
.sl i b{position:absolute;left:0;top:0;height:2px;width:62%;background:$accent}
.sl i u{position:absolute;left:62%;top:-5px;width:12px;height:12px;background:$core;margin-left:-6px}
.menu{top:40px;left:8px;width:280px;padding:6px 0}
.mi{padding:9px 16px}.mi.h{background:$dim;box-shadow:inset 2px 0 $accent}.sep{height:1px;background:$line;margin:6px 0}
.mi.dis{color:$faint}
.win{top:250px;left:470px;width:760px;height:470px;padding:0;background:$surface}
.hb{height:40px;background:$canvas;border-bottom:1px solid $line;display:flex;align-items:center;padding:0 12px;
 justify-content:space-between;letter-spacing:1px}
.x{width:28px;height:28px;border:1px solid $line_2;display:grid;place-items:center}
.wc{padding:22px;display:grid;gap:16px}
.row{display:flex;gap:12px;align-items:center}
.btn{background:$surface_2;border:1px solid $line;padding:7px 14px}
.btn.s{background:$accent;border-color:$accent;color:$on_accent;font-weight:700}
.btn.d{background:$alert_bg;border-color:$alert;color:$alert}
.en{flex:1;background:$canvas;border:1px solid $accent;padding:8px 10px;font-weight:500}
.sw{width:44px;height:22px;background:$accent;position:relative}.sw::after{content:'';position:absolute;right:2px;top:2px;width:18px;height:18px;background:$core}
.sw.o{background:$line_2}.sw.o::after{left:2px;right:auto}
.list{border:1px solid $line}.li{padding:10px 12px;border-bottom:1px solid $line;background:$canvas;display:flex;justify-content:space-between}
.li.sel{background:$accent;color:$on_accent}
.led{display:inline-block;width:6px;height:6px;margin-right:8px;vertical-align:middle}
.tag{font:500 12px '$font_mono_fb';letter-spacing:.5px;padding:3px 8px;border:1px solid}
.note{top:40px;left:50%;margin-left:-200px;width:400px;display:flex;gap:12px}
.note .ic{width:36px;height:36px;border:1px solid $line_2;display:grid;place-items:center;color:$accent}
.cap{position:absolute;bottom:14px;left:50%;transform:translateX(-50%);font:500 12px '$font_mono_fb';color:$faint;letter-spacing:1px}
.dash{position:absolute;bottom:0;left:0;right:0;height:44px;background:$canvas;border-top:1px solid $line;display:flex;gap:4px;padding:4px 8px}
.dash span{width:36px;border:1px solid $line;background:$surface}.dash span.r{box-shadow:inset 0 -2px $accent}
</style>
<div class="bar"><div class="b on">ACTIVITIES</div><div class="b clock">WED 10 DEC  10:42</div><div class="b">&#9679; &#9650; &#9646;</div></div>
<div class="panel menu"><div class="mi">Files</div><div class="mi h">Terminal</div><div class="mi">Obsidian</div><div class="sep"></div><div class="mi">Settings</div><div class="mi dis">Software updates (none)</div></div>
<div class="panel note"><div class="ic">&#9670;</div><div><div>BACKUP</div><div style="font-weight:500;color:$muted;font-size:13px">Sample notification text</div></div></div>
<div class="panel qs"><div class="sl">&#9728;<i><b></b><u></u></i></div><div class="sl">&#9835;<i><b style="width:40%"></b><u style="left:40%"></u></i></div>
<div class="grid"><div class="t c">Wi-Fi<small>sample-net</small></div><div class="t">Bluetooth<small>Off</small></div>
<div class="t c">Dark style<small>On</small></div><div class="t">Night light<small>Off</small></div></div></div>
<div class="panel win"><div class="hb"><span>TBA // SETTINGS</span><span class="x">&#10005;</span></div><div class="wc">
<div class="row"><div class="en">search_query_</div><div class="btn">Cancel</div><div class="btn s">APPLY</div></div>
<div class="row"><div class="sw"></div> Switch on <div class="sw o" style="margin-left:24px"></div> Switch off <div class="btn d" style="margin-left:auto">Remove</div></div>
<div class="list"><div class="li"><span>vps3</span><span class="tag" style="color:$active;border-color:$active;background:$active_bg"><i class="led" style="background:$active"></i>ACTIVE</span></div>
<div class="li sel"><span>probook-i5</span><span>selected row</span></div>
<div class="li"><span>rasp4b</span><span class="tag" style="color:$unknown;border-color:$unknown;background:$unknown_bg"><i class="led" style="background:$unknown"></i>UNKNOWN / OFFLINE</span></div>
<div class="li"><span>gate</span><span class="tag" style="color:$approval;border-color:$approval;background:$approval_bg"><i class="led" style="background:$approval"></i>APPROVAL</span></div></div>
</div></div>
<div class="dash"><span class="r"></span><span class="r"></span><span></span><span></span><span></span></div>
<div class="cap">MOCK-UP · $pname · NOT A SCREENSHOT · SAMPLE DATA</div>
"""


def main():
    """Writes generated/preview/desktop-<palette>.html; screenshots them to PNG when Playwright (Node) is around."""
    import string, subprocess, shutil
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for key in build.TOK["palettes"]:
        p = build.palette(key)
        p["wall"] = f"../wallpapers/cipher-{key}-4k.png"
        html = OUT / f"desktop-{key}.html"
        html.write_text(string.Template(PAGE).substitute(p))
        pages.append(str(html))
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
          "const p=await b.newPage({viewport:{width:1920,height:1080}});for(const f of process.argv.slice(1)){"
          "await p.goto('file://'+f);await p.waitForTimeout(300);await p.screenshot({path:f.replace(/html$/,'png')});}"
          "await b.close();})();")
    if shutil.which("node"):
        subprocess.run(["node", "-e", js, *pages], check=True)
        print("previews:", OUT)
    else:
        print("node/playwright not found: open the HTML files in", OUT)


if __name__ == "__main__":
    main()
