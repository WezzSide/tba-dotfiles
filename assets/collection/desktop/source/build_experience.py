#!/usr/bin/env python3
"""Rebuild TBA vector wallpapers and the self-contained offline showcase.
Needs Inkscape for raster exports; the showcase requires only Python 3.
Generated cinematic artwork is a preserved input, never recomputed here.
"""
from pathlib import Path
import argparse, base64, concurrent.futures, html, json, math, subprocess
import xml.etree.ElementTree as ET
from build_design_assets import TOKENS, png_export

ROOT = Path(__file__).resolve().parents[1]
VOID = TOKENS["profiles"]["void-black"]
PROFILES = {
    'void-black': {'name':'Void Black','accent':VOID['accent'],'theme':VOID['theme'],
                   'number':'04','description':'Void Black with a red agency emblem and high-contrast type.'},

    'redline': {'name':'Redline','accent':'#FF1744','theme':'TBA-Redline','number':'01','description':'Carbon black, machined metal, and a controlled crimson edge.'},
    'signal': {'name':'Signal Cyan','accent':'#27F3FF','theme':'TBA-Signal','number':'02','description':'Smoked glass and a precise electric-cyan signal.'},
    'blackout': {'name':'Blackout','accent':'#C1C7D0','theme':'TBA-Blackout','number':'03','description':'Graphite, silver relief, and an understated agency identity.'},
}
SIZES = {'4k':(3840,2160),'ultrawide':(3440,1440),'16x10':(1920,1200),'portrait':(2160,3840)}

def mark_body(profile):
    element=ET.parse(ROOT/'branding'/profile/'mark.svg').getroot()
    return element.attrib.get('viewBox','0 0 512 512'), ''.join(ET.tostring(c,encoding='unicode') for c in element)

def wallpaper(profile,w,h,lock=False):
    p=PROFILES[profile]; color=p['accent']; portrait=h>w
    view,body=mark_body(profile)
    sx=w/3840; sy=h/2160
    unit=min(w,h); em=unit*(.42 if portrait else .50)
    cx=w*(.50 if portrait or lock else .70)
    cy=h*(.51 if lock else .43 if portrait else .46)
    textx=w*.075; texty=h*(.83 if portrait else .80)
    grid=[]
    for n in range(13):
        x=w*.42+n*w*.055
        grid.append(f'<path d="M{x:.1f},0 L{x-h*.24:.1f},{h}" stroke="#FFFFFF" opacity=".018"/>')
    for n in range(5):
        rr=em*(.58+n*.105)
        grid.append(f'<path d="M {cx-rr*.6:.1f},{cy-rr*.8:.1f} A {rr:.1f},{rr:.1f} 0 0 1 {cx+rr*.98:.1f},{cy+rr*.20:.1f}" stroke="{color}" opacity="{.07 if n%2 else .14}" fill="none" stroke-width="{max(1,sx)}"/>')
    ticks=[]
    for n in range(48):
        angle=math.radians(n*7.5)
        if n%12 in (0,1,2):continue
        r=em*.68; extra=unit*(.010 if n%4==0 else .004)
        xx=cx+math.cos(angle)*r; yy=cy+math.sin(angle)*r
        tx=cx+math.cos(angle)*(r+extra); ty=cy+math.sin(angle)*(r+extra)
        ticks.append(f'<path d="M{xx:.2f},{yy:.2f}L{tx:.2f},{ty:.2f}" stroke="{color}" stroke-opacity=".18" stroke-width="{max(1,sx)}"/>')
    word=f'''<g font-family="DejaVu Sans, sans-serif"><text x="{textx}" y="{texty}" fill="#E5E7EB" font-weight="700" font-size="{unit*.034}" letter-spacing="{unit*.005}">THE BLACK AGENCY</text><rect x="{textx}" y="{texty+unit*.019}" width="{unit*.045}" height="{unit*.002}" fill="{color}"/><text x="{textx+unit*.061}" y="{texty+unit*.027}" fill="#7D8695" font-size="{unit*.010}" letter-spacing="{unit*.003}">{p['name'].upper()} / DESKTOP EDITION</text></g>'''
    if profile == 'void-black' and not lock:
        word = (f'<text x="{textx}" y="{texty}" font-family="JetBrains Mono,DejaVu Sans Mono,monospace" '
                f'fill="#E5E7EB" font-weight="700" font-size="{unit*.034}">{html.escape(VOID["wordmark"])}</text>')
    if lock:word=''
    canvas = VOID["canvas"] if profile == "void-black" else "#050608"
    mid = "#121317" if profile == "void-black" else "#0B0D11"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<title>THE BLACK AGENCY — {p['name']} {'lock-screen artwork' if lock else 'vector desktop wallpaper'}</title>
<desc>Original code-native companion design inspired by the user-supplied skull shield. All elements scale without raster enlargement.</desc>
<defs><radialGradient id="ambient"><stop stop-color="{color}" stop-opacity=".07"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient><linearGradient id="shade" x2="1" y2="1"><stop stop-color="{canvas}"/><stop offset=".6" stop-color="{mid}"/><stop offset="1" stop-color="{canvas}"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#shade)"/>
<ellipse cx="{cx}" cy="{cy}" rx="{em*1.1}" ry="{em*1.1}" fill="url(#ambient)"/>
{''.join(grid)}{''.join(ticks)}
<svg x="{cx-em/2}" y="{cy-em/2}" width="{em}" height="{em}" viewBox="{html.escape(view)}" opacity="{'.42' if lock else '.68'}">{body}</svg>
{word}
<path d="M{w*.93},{h*.90}h{-unit*.035}m{unit*.035},0v{-unit*.035}" fill="none" stroke="{color}" stroke-width="{unit*.001}" opacity=".6"/>
</svg>'''

def build_wallpapers(only=None):
    folder=ROOT/'wallpapers'; folder.mkdir(exist_ok=True)
    jobs=[]
    catalog_path = folder / 'vector-catalog.json'
    catalog = ([entry for entry in json.loads(catalog_path.read_text()) if entry['profile'] != only]
               if only and catalog_path.exists() else [])
    for profile in ([only] if only else PROFILES):
        for label,(w,h) in SIZES.items():
            filename=f'{profile}-vector-{label}'
            svg=folder/(filename+'.svg'); png=folder/(filename+'.png')
            svg.write_text(wallpaper(profile,w,h))
            jobs.append((svg,png))
            catalog.append({'profile':profile,'kind':'vector','format':label,'width':w,'height':h,'png':str(png.relative_to(ROOT)),'svg':str(svg.relative_to(ROOT))})
        filename=f'{profile}-lockscreen-4k'; svg=folder/(filename+'.svg');png=folder/(filename+'.png')
        svg.write_text(wallpaper(profile,3840,2160,True));jobs.append((svg,png))
        catalog.append({'profile':profile,'kind':'lockscreen-artwork','width':3840,'height':2160,'png':str(png.relative_to(ROOT)),'svg':str(svg.relative_to(ROOT))})
    def render(pair):
        svg,png=pair
        png_export(svg, png, int(ET.parse(svg).getroot().attrib['width']))
        # Wallpapers are opaque; dropping the alpha channel Inkscape writes saves about a fifth.
        from PIL import Image
        Image.open(png).convert('RGB').save(png, optimize=True)
        return png.name
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for name in pool.map(render,jobs):print('Rendered',name)
    (folder/'vector-catalog.json').write_text(json.dumps(catalog,indent=2)+'\n')

def datauri(path):
    p=ROOT/path; mime='image/svg+xml' if p.suffix=='.svg' else 'image/png'
    return f'data:{mime};base64,'+base64.b64encode(p.read_bytes()).decode()

def build_gallery():
    data={}
    for key,p in PROFILES.items():
        p=dict(p)
        p['format'] = 'vector-4k' if key == 'void-black' else 'cinematic'
        # A dithered 4K PNG is several MB; the vector profile previews from its SVG instead.
        p['wallpaper']=datauri(Path('wallpapers')/(key+'-'+p['format']+('.svg' if p['format']=='vector-4k' else '.png')))
        p['vector']=datauri(Path('wallpapers')/(key+'-vector-4k.svg'))
        p['lock']=datauri(Path('wallpapers')/(key+'-lockscreen-4k.svg'))
        p['mark']=datauri(Path('branding')/key/'mark.svg')
        # Freedesktop names are actual delivered theme icons, not stock substitutions.
        names=['folder','folder-documents','folder-download','utilities-terminal','system-file-manager','web-browser','preferences-system','tba-agency']
        p['icons']={}
        for name in names:
            candidates=list((ROOT/'icons'/p['theme']).rglob(name+'.svg'))
            if candidates:p['icons'][name]=datauri(candidates[0].relative_to(ROOT))
        data[key]=p
    text=TEMPLATE.replace('__DATA__',json.dumps(data,separators=(',',':')))
    (ROOT/'START-HERE.html').write_text(text)
    print('Built START-HERE.html',len(text),'bytes')

TEMPLATE=r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>THE BLACK AGENCY · Zorin Desktop Collection</title>
<style>
:root{--accent:#ff1744;--bg:#050608;--surface:#121317;--line:#252831;--ink:#e5e7eb;--dim:#929aa9;color-scheme:dark;font-family:Inter,"DejaVu Sans",system-ui,sans-serif}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-size:15px;line-height:1.6}button,a{touch-action:manipulation}button{font:inherit;cursor:pointer}button:focus-visible,a:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:4px}a{color:inherit}button{border:1px solid var(--line);background:#15181e;color:var(--ink);border-radius:7px;padding:9px 16px}button[aria-selected=true],button.active{border-color:var(--accent);box-shadow:inset 0 -2px var(--accent)}.wrap{max-width:1440px;margin:auto;padding:0 52px}.top{display:flex;justify-content:space-between;align-items:center;gap:20px;padding:28px 0;border-bottom:1px solid var(--line)}.brand{display:flex;gap:13px;align-items:center;font-size:12px;font-weight:800;letter-spacing:.15em}.brand img{width:40px;height:40px}.eyebrow,.mono{font-family:"DejaVu Sans Mono",monospace}.eyebrow{font-size:11px;letter-spacing:.18em;color:var(--dim)}.eyebrow i{display:inline-block;width:6px;height:6px;background:var(--accent);margin-right:12px}.tag{border:1px solid var(--line);border-radius:30px;font-size:10px;letter-spacing:.14em;padding:7px 13px;color:var(--dim)}header{padding:62px 0 30px;display:grid;grid-template-columns:1.3fr 1fr;gap:70px;align-items:end}h1{font-size:clamp(32px,4vw,60px);line-height:1.04;letter-spacing:-.055em;margin:18px 0 20px;font-weight:800}h1 span{color:var(--accent)}h2{font-size:30px;letter-spacing:-.035em;margin:0 0 8px}h3{margin:0 0 7px;font-size:17px}p{color:var(--dim);margin:0 0 14px}header p{max-width:440px}.controls{display:flex;justify-content:space-between;align-items:center;gap:16px;margin:20px 0}.tabs{display:flex;gap:8px;flex-wrap:wrap}.tabs button{font-size:12px}.tabs .dot{width:6px;height:6px;display:inline-block;border-radius:50%;margin-right:8px}.tiny{font-size:11px;color:var(--dim)}.desktop{aspect-ratio:16/9;position:relative;border:1px solid #353944;border-radius:13px;overflow:hidden;background:#050608;box-shadow:0 25px 90px #0009}.wall{position:absolute;inset:0;background-size:cover;background-position:center;transition:background-image .2s}.desktop .bar{position:absolute;top:0;left:0;right:0;height:30px;display:flex;justify-content:space-between;align-items:center;padding:0 15px;background:#080a0ed9;backdrop-filter:blur(20px);border-bottom:1px solid #ffffff0b;font-size:9px;letter-spacing:.02em}.bar .agency{font-weight:700;letter-spacing:.10em}.bar img{width:14px;height:14px;vertical-align:middle;margin-right:8px}.sample-label{position:absolute;right:14px;bottom:13px;color:#b5bccb;font:9px "DejaVu Sans Mono",monospace;letter-spacing:.1em}.window{position:absolute;left:5%;top:12%;width:44%;border:1px solid #ffffff1c;background:#12151bef;box-shadow:0 14px 50px #0009;border-radius:9px;overflow:hidden}.titlebar{height:36px;border-bottom:1px solid #ffffff0b;display:flex;align-items:center;justify-content:space-between;padding:0 13px;font-size:10px;background:#1c1f26}.wbuttons{display:flex;gap:5px}.wbuttons b{display:block;width:6px;height:6px;border:1px solid #686e7b;border-radius:50%}.wbuttons b:last-child{background:var(--accent);border-color:var(--accent)}.files{display:flex;min-height:150px}.sidebar{width:28%;border-right:1px solid #ffffff08;padding:13px 8px;font-size:9px;display:flex;flex-direction:column;gap:7px;background:#0e1015}.sidebar span{border-radius:4px;padding:5px 7px}.sidebar .selected{background:#ffffff0a;color:var(--accent)}.folders{display:flex;flex:1;align-items:center;justify-content:space-around;padding:10px}.folder{text-align:center;font-size:8px;color:#aeb7c5}.folder img{display:block;width:39px;height:39px;margin:0 auto 8px}.window.terminal{top:auto;bottom:18%;left:12%;width:40%}.console{font-family:"DejaVu Sans Mono",monospace;font-size:clamp(7px,.8vw,10px);line-height:1.9;padding:14px 18px;min-height:85px}.console .accent{color:var(--accent)}.console .comment{color:#7d8797}.dock{position:absolute;bottom:3.5%;left:50%;transform:translateX(-50%);display:flex;gap:10px;padding:10px 15px;border-radius:13px;border:1px solid #ffffff1a;background:#12151bdc;box-shadow:0 6px 30px #0008;backdrop-filter:blur(15px)}.dock img{width:31px;height:31px;object-fit:contain}.desktop.clean .window{display:none}.desktop.lockmode .window,.desktop.lockmode .bar,.desktop.lockmode .dock{display:none}.lockclock{display:none;position:absolute;top:15%;width:100%;text-align:center}.lockmode .lockclock{display:block}.lockclock strong{display:block;font-weight:300;font-size:clamp(26px,6vw,75px);line-height:1.2}.lockclock span{font-size:11px;color:#939dac}.caption{display:flex;justify-content:space-between;gap:20px;padding:14px 3px;font-size:11px;color:var(--dim)}.section{padding:46px 0;border-top:1px solid var(--line);margin-top:28px}.section-header{display:flex;justify-content:space-between;align-items:end;gap:30px;margin-bottom:24px}.section-header p{font-size:13px;max-width:410px;margin:0}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.card{background:#0c0e12;border:1px solid var(--line);border-radius:10px;overflow:hidden}.thumb{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}.card-text{padding:20px}.card .number{font-size:10px;letter-spacing:.2em;color:var(--dim);margin-bottom:7px}.card p{font-size:12px;min-height:40px}.download{display:inline-block;border-bottom:1px solid var(--accent);font-size:11px;text-decoration:none;padding-bottom:3px}.grid-two{display:grid;grid-template-columns:1fr 1fr;gap:22px}.sample{padding:25px;background:#0e1015;border:1px solid var(--line);border-radius:10px}.swatches{display:flex;gap:9px;margin:20px 0}.swatch{height:48px;flex:1;border:1px solid #ffffff15;border-radius:5px}.tokenlist{display:flex;justify-content:space-between;gap:15px;font:10px "DejaVu Sans Mono",monospace;color:var(--dim);flex-wrap:wrap}.iconstrip{display:flex;gap:15px;margin:27px 0;flex-wrap:wrap}.iconstrip img{width:40px;height:40px}.samplebuttons{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:18px}.primary{background:var(--accent);color:#050608;border-color:var(--accent);font-weight:700}.text-field{width:100%;border:1px solid #3c424e;border-radius:6px;background:#080a0d;padding:10px 12px;color:var(--ink);font:inherit;margin-top:14px}.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin:24px 0}.step b{font:12px "DejaVu Sans Mono",monospace;color:var(--accent);display:block;margin-bottom:12px}.step h3{font-size:15px}.step p{font-size:12px}code,pre{font-family:"DejaVu Sans Mono",monospace}pre{padding:22px;border-radius:8px;background:#080a0e;border:1px solid var(--line);color:#c8d0df;font-size:12px;overflow:auto;line-height:1.9}.note{border-left:2px solid var(--accent);padding:9px 18px;font-size:12px;margin:24px 0;color:var(--dim)}.footer{display:flex;justify-content:space-between;gap:20px;border-top:1px solid var(--line);padding:28px 0 42px;font-size:11px;color:var(--dim)}.pillrow{display:flex;gap:9px;flex-wrap:wrap}.pillrow span{font-size:10px;border:1px solid var(--line);padding:5px 10px;border-radius:30px}button.secondary{font-size:11px;padding:7px 11px}.controls-extra{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.visually-hidden{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}
@media(max-width:800px){.wrap{padding:0 20px}header{grid-template-columns:1fr;gap:0;padding-top:35px}header p{max-width:none}.top .tag{display:none}.controls{align-items:flex-start;flex-direction:column}.cards,.grid-two{grid-template-columns:1fr}.steps{grid-template-columns:1fr;gap:12px}.section-header{align-items:flex-start;flex-direction:column;gap:6px}.desktop{border-radius:7px}.desktop .bar{height:20px;font-size:7px;padding:0 7px}.window{top:13%;width:48%;left:4%}.window .titlebar{height:22px;font-size:7px;padding:0 6px}.files{min-height:75px}.sidebar{font-size:6px;gap:1px;padding:3px;width:30%}.sidebar span{padding:3px}.folders{padding:5px}.folder img{width:22px;height:22px;margin-bottom:3px}.folder{font-size:5px}.console{padding:6px 8px;font-size:6px;min-height:45px}.window.terminal{bottom:16%;width:46%;left:10%}.dock{gap:6px;padding:5px 8px;border-radius:8px}.dock img{width:18px;height:18px}.sample-label{font-size:5px;right:6px;bottom:6px}.caption{font-size:9px}.lockclock span{font-size:8px}.section{padding:30px 0}.footer{flex-direction:column}.brand{font-size:10px}.brand img{width:30px;height:30px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head><body><main class="wrap">
<nav class="top" aria-label="Collection"><div class="brand"><img id="brandmark" alt="Agency skull-and-shield companion mark">THE BLACK AGENCY</div><span class="tag">ZORIN DESKTOP COLLECTION · 1.1.0</span></nav>
<header><div><div class="eyebrow"><i></i>DESIGNED AROUND YOUR IDENTITY</div><h1>Your desktop.<br><span>Your agency.</span></h1></div><div><p>A complete visual system drawn from your original artwork. Cinematic backgrounds, geometric icons, carefully tuned dark surfaces, and four profiles.</p><div class="pillrow"><span>4 PROFILES</span><span>EDITABLE SOURCE</span><span>OFFLINE PREVIEW</span></div></div></header>
<div class="controls"><div class="tabs" role="tablist" aria-label="Theme profile"><button role="tab" data-profile="void-black" aria-selected="true"><span class="dot" style="background:#ff1744"></span>Void Black</button><button role="tab" data-profile="redline" aria-selected="false"><span class="dot" style="background:#ff1744"></span>Redline</button><button role="tab" data-profile="signal" aria-selected="false"><span class="dot" style="background:#27f3ff"></span>Signal Cyan</button><button role="tab" data-profile="blackout" aria-selected="false"><span class="dot" style="background:#c1c7d0"></span>Blackout</button></div><div class="controls-extra"><button class="secondary" id="wallpaperToggle" aria-pressed="false">Use vector wallpaper</button><button class="secondary" id="cleanToggle" aria-pressed="false">Hide sample windows</button><button class="secondary" id="lockToggle" aria-pressed="false">Lock-screen artwork</button></div></div>
<section class="desktop" id="desktop" aria-label="Illustrative desktop layout preview"><div class="wall" id="wall"></div><div class="bar"><span class="agency"><img id="panelmark" alt="">THE BLACK AGENCY</span><span>Wednesday · 18 November</span><span>Desktop preview</span></div><div class="window"><div class="titlebar"><span>Files / Workspaces</span><span class="wbuttons"><b></b><b></b><b></b></span></div><div class="files"><div class="sidebar"><span class="selected">Workspaces</span><span>Documents</span><span>Downloads</span><span>Pictures</span></div><div class="folders"><div class="folder"><img data-icon="folder" alt="">Projects</div><div class="folder"><img data-icon="folder-documents" alt="">Design assets</div><div class="folder"><img data-icon="folder-download" alt="">References</div></div></div></div><div class="window terminal"><div class="titlebar"><span>Terminal / profile preview</span><span class="wbuttons"><b></b><b></b><b></b></span></div><div class="console"><span class="comment"># THE BLACK AGENCY</span><br><span class="accent">❯</span> printf 'THE BLACK AGENCY\n'<br>THE BLACK AGENCY<br><span class="accent">❯</span> <span aria-hidden="true">▌</span></div></div><div class="lockclock"><strong>09:41</strong><span>Illustrative clock · artwork preview</span></div><div class="dock" aria-label="Example dock"><img data-icon="tba-agency" alt="Agency"><img data-icon="system-file-manager" alt="Files"><img data-icon="utilities-terminal" alt="Terminal"><img data-icon="web-browser" alt="Browser"><img data-icon="preferences-system" alt="Settings"></div><div class="sample-label">ILLUSTRATIVE LAYOUT · NOT A LIVE OS SESSION</div></section>
<div class="caption"><span id="profilecaption">Redline — Carbon black, machined metal, and a controlled crimson edge.</span><span>Original artwork preserved. New assets coordinated.</span></div>
<section class="section"><div class="section-header"><div class="eyebrow">01 / WALLPAPER COLLECTION</div><p>Choose the cinematic identity for atmosphere, or a crisp vector design for work. The included vector exports cover 4K, ultrawide, 16:10, portrait, and lock-screen layouts.</p></div><div class="cards" id="wallpaperCards"></div><div class="note">Resolution transparency: cinematic originals are 1672 × 941. Vector desktop PNGs are supplied at 3840 × 2160, 3440 × 1440, 1920 × 1200, and 2160 × 3840, alongside editable SVGs. The cinematic images have not been labelled or presented as native 4K.</div></section>
<section class="section"><div class="section-header"><div><div class="eyebrow">02 / A COORDINATED SYSTEM</div><h2>Details that belong together.</h2></div><p>The same palette carries across brand marks, folder icons, GTK3 controls, shell styling, cursor artwork, and terminal profiles.</p></div><div class="grid-two"><div class="sample"><h3>Material & colour</h3><p class="tiny">Near-black surfaces with a visible keyboard focus and restrained accents.</p><div class="swatches"><div class="swatch" style="background:#050608"></div><div class="swatch" style="background:#121317"></div><div class="swatch" style="background:var(--accent)"></div><div class="swatch" style="background:#e5e7eb"></div></div><div class="tokenlist"><span>VOID<br>#050608</span><span>CARBON<br>#121317</span><span id="accentlabel">REDLINE<br>#FF1744</span><span>INK<br>#E5E7EB</span></div><div class="samplebuttons"><button class="primary" type="button" id="previewbutton">Preview active style</button><button type="button" id="alternatebutton">Alternate style</button><span class="tiny" id="samplestatus" aria-live="polite">Interactive style samples</span></div><label class="visually-hidden" for="sampleinput">Sample editable text</label><input id="sampleinput" class="text-field" value="THE BLACK AGENCY" aria-label="Sample editable text field"></div><div class="sample"><h3>A recognizable visual language</h3><p class="tiny">Editable SVG icons inherit missing application symbols from your installed desktop theme.</p><div class="iconstrip"><img data-icon="folder" alt="Folder"><img data-icon="folder-documents" alt="Documents"><img data-icon="folder-download" alt="Downloads"><img data-icon="utilities-terminal" alt="Terminal"><img data-icon="system-file-manager" alt="Files"><img data-icon="preferences-system" alt="Settings"></div><p class="tiny">The small skull-shield mark is a newly drawn companion to your original brand, designed for clear use at desktop sizes. Your original images remain unchanged in the reference folder.</p><div class="pillrow"><span>SVG + PNG MARKS</span><span>GTK3 + OPTIONAL SHELL</span><span>TERMINAL PALETTES</span></div></div></div></section>
<section class="section"><div class="section-header"><div><div class="eyebrow">03 / GET STARTED</div><h2>Ready to make it yours.</h2></div><p>Open a Terminal in the extracted package on your Zorin desktop. Review the dry run, then apply your preferred profile.</p></div><div class="steps"><div class="step"><b>01</b><h3>Check your desktop</h3><p>The read-only doctor reports the actual OS, desktop session, and available settings.</p></div><div class="step"><b>02</b><h3>Preview the changes</h3><p>The dry run shows the user-local files and desktop preferences that will be changed.</p></div><div class="step"><b>03</b><h3>Apply & refine</h3><p>Activate the base profile, then choose optional application, terminal, sound, or shell styling.</p></div></div><pre id="commands">python3 scripts/tba_desktop.py doctor
bash install.sh --profile redline --dry-run
bash install.sh --profile redline</pre><p class="tiny">Restore with <code>bash uninstall.sh</code>. Read <code>docs/INSTALLATION.md</code> for profile switching, optional flags, backup behaviour, and conflict handling.</p><div class="note">This is a desktop customisation package for an existing licensed Zorin OS installation. The preview is an illustration of the design. The themes include GTK4 palettes and Zorin’s native libadwaita opt-in; GNOME Shell styling is opt-in and requires the compatible User Themes extension already enabled. Boot and login materials are supplied as artwork and are not activated by the installer. Validation on your actual Zorin desktop remains pending.</div></section>
<footer class="footer"><span>THE BLACK AGENCY · Desktop Collection 1.1.0 · 18 November 2026</span><span>Local preview · No trackers · No network requests</span></footer></main>
<script>
const DATA=__DATA__;let current='void-black',vector=false,lock=false;
const $=s=>document.querySelector(s);const $$=s=>[...document.querySelectorAll(s)];
function render(){const d=DATA[current];document.documentElement.style.setProperty('--accent',d.accent);$('#brandmark').src=d.mark;$('#panelmark').src=d.mark;$('#wall').style.backgroundImage='url("'+(lock?d.lock:vector?d.vector:d.wallpaper)+'")';$('#profilecaption').textContent=d.name+' — '+d.description;$('#accentlabel').innerHTML=d.name.toUpperCase()+'<br>'+d.accent;$('#commands').textContent='python3 scripts/tba_desktop.py doctor\nbash install.sh --profile '+current+' --dry-run\nbash install.sh --profile '+current;$$('[data-profile]').forEach(b=>b.setAttribute('aria-selected',String(b.dataset.profile===current)));$$('[data-icon]').forEach(img=>img.src=d.icons[img.dataset.icon]||d.mark);$('#desktop').classList.toggle('lockmode',lock);}
$$('[data-profile]').forEach(b=>{b.addEventListener('click',()=>{current=b.dataset.profile;render();});b.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;e.preventDefault();const tabs=$$('[data-profile]');let n=tabs.indexOf(b);n=e.key==='Home'?0:e.key==='End'?tabs.length-1:(n+(e.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;tabs[n].click();tabs[n].focus();});});
$('#wallpaperToggle').onclick=()=>{vector=!vector;$('#wallpaperToggle').textContent=vector?'Use cinematic wallpaper':'Use vector wallpaper';$('#wallpaperToggle').setAttribute('aria-pressed',String(vector));render();};
$('#cleanToggle').onclick=()=>{const hidden=$('#desktop').classList.toggle('clean');$('#cleanToggle').textContent=hidden?'Show sample windows':'Hide sample windows';$('#cleanToggle').setAttribute('aria-pressed',String(hidden));};
$('#lockToggle').onclick=()=>{lock=!lock;$('#lockToggle').setAttribute('aria-pressed',String(lock));$('#lockToggle').textContent=lock?'Return to desktop':'Lock-screen artwork';render();};
$('#previewbutton').onclick=()=>$('#samplestatus').textContent=DATA[current].name+' sample selected';$('#alternatebutton').onclick=()=>{const keys=Object.keys(DATA);current=keys[(keys.indexOf(current)+1)%keys.length];render();$('#samplestatus').textContent=DATA[current].name+' sample selected';};
$('#wallpaperCards').innerHTML=Object.entries(DATA).map(([key,d])=>'<article class="card"><img class="thumb" src="'+d.wallpaper+'" alt="'+d.name+' desktop wallpaper"><div class="card-text"><div class="number">'+d.number+' / THE BLACK AGENCY</div><h3>'+d.name+'</h3><p>'+d.description+'</p><a class="download" href="'+d.wallpaper+'" download="tba-'+key+'-'+d.format+'.png">Save original wallpaper ↗</a></div></article>').join('');render();
</script></body></html>'''

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--wallpapers',action='store_true');p.add_argument('--gallery',action='store_true');p.add_argument('--profile', choices=PROFILES);a=p.parse_args()
    if a.wallpapers:build_wallpapers(a.profile)
    if a.gallery:build_gallery()
    if not (a.wallpapers or a.gallery):p.print_help()
