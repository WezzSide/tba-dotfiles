#!/usr/bin/env python3
"""TBA // CIPHER for LibreOffice -- generator.

Builds Writer/Calc/Impress templates, a colour palette (.soc), an
application colour scheme and one installable extension (.oxt) from the
Cipher R4 tokens. Run:  python3 build.py   (writes ./dist)

All brand values live in TOK below (copied from foundation/tokens.json,
release 20261210-cipher-r4, profiles "paper" and "redline").
"""
import os, re, zipfile, shutil, datetime
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
DIST = os.path.join(HERE, "..", "dist")
VERSION = "1.3.0"

# ---------------------------------------------------------------- tokens
PAPER = dict(canvas="#FFFFFF", surface="#F2F4F6", ink="#171B20", secondary="#404956",
             border="#75808C", control="#536170", hover="#E2E9F0", link="#00546A",
             alert="#98203B", accent="#9C1632")
DARK = dict(canvas="#050608", surface="#121317", surface2="#1B1E24", ink="#E5E7EB",
            secondary="#B1BAC7", border="#48515F", control="#737E8C", hover="#252B35",
            focus="#67E8F9", link="#70E8F9", alert="#FF6781", accent="#FF1744")
ACCENTS = {"Redline": "#FF1744", "Signal": "#00E5FF", "Blackout": "#D1D5DB", "Void Black": "#00FF41"}
STATES = [("Nominal", "#65D68B"), ("Inference active", "#00FF41"), ("Approval required", "#FFD166"),
          ("Alert", "#FF6781"), ("Unknown / Offline", "#B1BAC7")]
# Paper-legible status pairs (text, background). (ASSUMED) not yet in tokens.json.
PAPER_STATES = {"Nominaal": ("#1D6B3A", "#E3F3E8"), "Actief": ("#0B5E2B", "#D9F7E2"),
                "Goedkeuring": ("#7A5200", "#FFF1CC"), "Alarm": ("#98203B", "#FBE3E8"),
                "Onbekend": ("#404956", "#ECEEF1")}
DIGEST = "D7B801DDE8591EFC002A677126E5968BB910E9A5C0F36BCA7BB773DAF02784E0"
PHRASE = "THE BLACK AGENCY // AUTONOMOUS CYBER OPERATIONS"
F_DISPLAY, F_TEXT, F_MONO = "Chakra Petch", "Liberation Sans", "Iosevka Nerd Font Mono"

def ls(em, pt):  # letter-spacing for tracked caps, in cm
    return f"{em * pt * 0.03528:.3f}cm"

# ---------------------------------------------------------------- marks
def _read(name):
    with open(os.path.join(ASSETS, name), encoding="utf-8") as f:
        return f.read()

def mark_svg(ink, cut, accent):
    s = _read("core-redline.svg")
    s = s.replace("#E5E7EB", "@INK@").replace("#050608", "@CUT@").replace("#FF1744", "@ACC@")
    return s.replace("@INK@", ink).replace("@CUT@", cut).replace("@ACC@", accent)

def micro_svg(ink):
    return _read("micro-redline.svg").replace("#E5E7EB", ink)

IMAGES = {
    "mark-paper.svg": lambda: mark_svg(PAPER["ink"], PAPER["canvas"], PAPER["accent"]),
    "mark-dark.svg": lambda: mark_svg(DARK["ink"], DARK["canvas"], DARK["accent"]),
    "micro-dark.svg": lambda: micro_svg(DARK["ink"]),
    "micro-paper.svg": lambda: micro_svg(PAPER["ink"]),
    "seal-redline.svg": lambda: _read("seal-redline.svg"),
}
MARK_RATIO = 316 / 260  # core viewBox h/w

# ---------------------------------------------------------------- ODF plumbing
NS = ('xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
      'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
      'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
      'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
      'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" '
      'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
      'xmlns:xlink="http://www.w3.org/1999/xlink" '
      'xmlns:dc="http://purl.org/dc/elements/1.1/" '
      'xmlns:meta="urn:oasis:names:tc:opendocument:xmlns:meta:1.0" '
      'xmlns:number="urn:oasis:names:tc:opendocument:xmlns:datastyle:1.0" '
      'xmlns:presentation="urn:oasis:names:tc:opendocument:xmlns:presentation:1.0" '
      'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" '
      'xmlns:of="urn:oasis:names:tc:opendocument:xmlns:of:1.2" '
      'xmlns:loext="urn:org:documentfoundation:names:experimental:office:xmlns:loext:1.0" '
      'office:version="1.3"')

FONTS = f'''<office:font-face-decls>
 <style:font-face style:name="{F_DISPLAY}" svg:font-family="&apos;{F_DISPLAY}&apos;" style:font-family-generic="swiss"/>
 <style:font-face style:name="{F_TEXT}" svg:font-family="&apos;{F_TEXT}&apos;" style:font-family-generic="swiss" style:font-pitch="variable"/>
 <style:font-face style:name="{F_MONO}" svg:font-family="&apos;{F_MONO}&apos;" style:font-family-generic="modern" style:font-pitch="fixed"/>
</office:font-face-decls>'''

MIME = {"ott": "application/vnd.oasis.opendocument.text-template",
        "ots": "application/vnd.oasis.opendocument.spreadsheet-template",
        "otp": "application/vnd.oasis.opendocument.presentation-template"}

def meta(title, subject):
    now = datetime.datetime(2026, 12, 11, 9, 0, 0).isoformat()
    return (f'<?xml version="1.0" encoding="UTF-8"?><office:document-meta {NS}><office:meta>'
            f'<meta:generator>TBA Cipher LibreOffice kit {VERSION}</meta:generator>'
            f'<dc:title>{escape(title)}</dc:title><dc:subject>{escape(subject)}</dc:subject>'
            f'<meta:initial-creator>The Black Agency</meta:initial-creator>'
            f'<meta:creation-date>{now}</meta:creation-date><dc:date>{now}</dc:date>'
            f'<meta:keyword>TBA</meta:keyword><meta:keyword>Cipher</meta:keyword>'
            f'<meta:user-defined meta:name="Classificatie">TBA // INTERN</meta:user-defined>'
            f'</office:meta></office:document-meta>')

def write_odf(path, kind, content, styles, metaxml, images=()):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    man = [f'<manifest:file-entry manifest:full-path="/" manifest:version="1.3" manifest:media-type="{MIME[kind]}"/>']
    for n in ("content.xml", "styles.xml", "meta.xml"):
        man.append(f'<manifest:file-entry manifest:full-path="{n}" manifest:media-type="text/xml"/>')
    for img in images:
        man.append(f'<manifest:file-entry manifest:full-path="Pictures/{img}" manifest:media-type="image/svg+xml"/>')
    manifest = ('<?xml version="1.0" encoding="UTF-8"?><manifest:manifest '
                'xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.3">'
                + "".join(man) + '</manifest:manifest>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), MIME[kind], compress_type=zipfile.ZIP_STORED)
        for n, data in (("content.xml", content), ("styles.xml", styles), ("meta.xml", metaxml),
                        ("META-INF/manifest.xml", manifest)):
            z.writestr(n, data, compress_type=zipfile.ZIP_DEFLATED)
        for img in images:
            z.writestr("Pictures/" + img, IMAGES[img](), compress_type=zipfile.ZIP_DEFLATED)

def img(name, w_cm, anchor="as-char", style="frImg", extra=""):
    h = w_cm * (MARK_RATIO if name.startswith("mark") else 1.0)
    return (f'<draw:frame draw:style-name="{style}" draw:name="{name}" text:anchor-type="{anchor}" '
            f'svg:width="{w_cm:.3f}cm" svg:height="{h:.3f}cm" {extra}>'
            f'<draw:image xlink:href="Pictures/{name}" xlink:type="simple" xlink:show="embed" xlink:actuate="onLoad"/>'
            f'</draw:frame>')

def ph(label, kind="text"):
    """Click-to-replace placeholder (Writer)."""
    return (f'<text:placeholder text:placeholder-type="{kind}" text:description="{escape(label)}">'
            f'&lt;{escape(label)}&gt;</text:placeholder>')

# ================================================================ WRITER
P = PAPER

def pstyle(name, display=None, parent="Standard", cls="text", nxt=None, para="", txt="", extra="", tabs=""):
    disp = f' style:display-name="{display}"' if display else ""
    n = f' style:next-style-name="{nxt}"' if nxt else ""
    par = f' style:parent-style-name="{parent}"' if parent else ""
    return (f'<style:style style:name="{name}"{disp} style:family="paragraph"{par}{n} style:class="{cls}"{extra}>'
            + (f'<style:paragraph-properties {para}><style:tab-stops>{tabs}</style:tab-stops></style:paragraph-properties>' if tabs else f'<style:paragraph-properties {para}/>')
            + f'<style:text-properties {txt}/></style:style>')

def cstyle(name, display, txt):
    return (f'<style:style style:name="{name}" style:display-name="{display}" style:family="text">'
            f'<style:text-properties {txt}/></style:style>')

HAIR = f"0.5pt solid {P['border']}"
RULE_INK = f"0.75pt solid {P['ink']}"
RULE_ACC = f"2pt solid {P['accent']}"

def heading(n, size, space_above, color, upper=True, font=F_DISPLAY, weight="600"):
    up = ' fo:text-transform="uppercase"' if upper else ""
    return pstyle(f"Heading_20_{n}", f"Heading {n}", "Heading", "text", "Text_20_body",
                  para=f'fo:margin-top="{space_above}" fo:margin-bottom="0.18cm" fo:keep-with-next="always"',
                  txt=f'style:font-name="{font}" fo:font-size="{size}pt" fo:font-weight="{weight}" '
                      f'fo:color="{color}" fo:letter-spacing="{ls(0.08 if upper else 0.0, size)}"{up}',
                  extra=f' style:default-outline-level="{n}"')

def writer_styles(outline_numbers=False):
    s = []
    s.append(f'''<style:default-style style:family="graphic"><style:graphic-properties draw:stroke="none" draw:fill="none"/></style:default-style>
<style:default-style style:family="paragraph">
 <style:paragraph-properties fo:hyphenation-ladder-count="no-limit" style:writing-mode="page" style:tab-stop-distance="1.25cm"/>
 <style:text-properties style:font-name="{F_TEXT}" fo:font-size="10pt" fo:language="nl" fo:country="NL" fo:color="{P['ink']}" fo:hyphenate="false"/>
</style:default-style>
<style:default-style style:family="table"><style:table-properties table:border-model="collapsing"/></style:default-style>''')
    s.append(pstyle("Standard", None, None, "text", para='fo:line-height="140%"', txt=f'style:font-name="{F_TEXT}" fo:font-size="10pt"'))
    s.append(pstyle("Text_20_body", "Text body", "Standard", "text", para='fo:margin-top="0cm" fo:margin-bottom="0.22cm" fo:line-height="140%"'))
    s.append(pstyle("Heading", None, "Standard", "text", "Text_20_body",
                    para='fo:margin-top="0.42cm" fo:margin-bottom="0.2cm" fo:keep-with-next="always" fo:line-height="115%"',
                    txt=f'style:font-name="{F_DISPLAY}" fo:font-size="14pt" fo:font-weight="600" fo:color="{P["ink"]}"'))
    s.append(heading(1, 16, "0.7cm", P["ink"]))
    s.append(heading(2, 12, "0.5cm", P["ink"]))
    s.append(heading(3, 10.5, "0.4cm", P["accent"]))
    s.append(heading(4, 10, "0.3cm", P["secondary"], upper=False, font=F_TEXT, weight="bold"))
    s.append(pstyle("Title", None, "Heading", "chapter", "Subtitle",
                    para='fo:margin-top="0cm" fo:margin-bottom="0.15cm" fo:line-height="105%"',
                    txt=f'style:font-name="{F_DISPLAY}" fo:font-size="30pt" fo:font-weight="600" fo:text-transform="uppercase" fo:letter-spacing="{ls(0.06, 30)}"'))
    s.append(pstyle("Subtitle", None, "Heading", "chapter", "Text_20_body",
                    para='fo:margin-top="0cm" fo:margin-bottom="0.5cm"',
                    txt=f'style:font-name="{F_TEXT}" fo:font-size="13pt" fo:font-weight="normal" fo:color="{P["secondary"]}"'))
    s.append(pstyle("TBA_20_Label", "TBA Label", "Standard", "extra", None,
                    para='fo:margin-top="0cm" fo:margin-bottom="0.08cm" fo:line-height="120%" fo:keep-with-next="always"',
                    txt=f'style:font-name="{F_MONO}" fo:font-size="7.5pt" fo:color="{P["accent"]}" fo:text-transform="uppercase" fo:letter-spacing="{ls(0.12, 7.5)}"'))
    s.append(pstyle("TBA_20_Klein", "TBA Klein", "Standard", "extra", None,
                    para='fo:margin-bottom="0.1cm" fo:line-height="130%"', txt=f'fo:font-size="8pt" fo:color="{P["secondary"]}"'))
    s.append(pstyle("TBA_20_Code", "TBA Code", "Standard", "extra", None,
                    para=f'fo:margin-left="0cm" fo:margin-top="0.1cm" fo:margin-bottom="0.25cm" fo:line-height="130%" '
                         f'fo:background-color="{P["surface"]}" fo:padding="0.22cm" fo:border-left="1.5pt solid {P["ink"]}" '
                         f'fo:border-right="none" fo:border-top="none" fo:border-bottom="none" style:join-border="true"',
                    txt=f'style:font-name="{F_MONO}" fo:font-size="8.5pt"'))
    s.append(pstyle("TBA_20_Callout", "TBA Callout", "Text_20_body", "extra", "Text_20_body",
                    para=f'fo:margin-top="0.15cm" fo:margin-bottom="0.3cm" fo:background-color="{P["surface"]}" '
                         f'fo:padding="0.25cm" fo:border-left="{RULE_ACC}" fo:border-right="none" fo:border-top="none" fo:border-bottom="none" style:join-border="true"'))
    s.append(pstyle("TBA_20_Classificatie", "TBA Classificatie", "Standard", "extra", None,
                    para=f'fo:text-align="center" fo:padding="0.08cm" fo:border="{RULE_ACC}" fo:margin-bottom="0.3cm"',
                    txt=f'style:font-name="{F_MONO}" fo:font-size="8pt" fo:font-weight="bold" fo:color="{P["accent"]}" fo:letter-spacing="{ls(0.18, 8)}"'))
    s.append(pstyle("TBA_20_Lijn", "TBA Lijn", "Standard", "extra", None,
                    para=f'fo:margin-top="0.1cm" fo:margin-bottom="0.35cm" fo:line-height="0.1cm" fo:border-bottom="{RULE_ACC}" fo:padding="0cm" fo:border-top="none" fo:border-left="none" fo:border-right="none"',
                    txt='fo:font-size="2pt"'))
    s.append(pstyle("Quotations", None, "Text_20_body", "html",
                    para=f'fo:margin-left="0.6cm" fo:margin-right="0.6cm" fo:border-left="{HAIR}" fo:padding-left="0.3cm" fo:border-right="none" fo:border-top="none" fo:border-bottom="none"',
                    txt=f'fo:font-style="italic" fo:color="{P["secondary"]}"'))
    s.append(pstyle("Table_20_Contents", "Table Contents", "Standard", "extra", para='fo:line-height="125%"', txt='fo:font-size="9pt"'))
    s.append(pstyle("Table_20_Heading", "Table Heading", "Table_20_Contents", "extra",
                    txt=f'style:font-name="{F_MONO}" fo:font-size="7.5pt" fo:font-weight="bold" fo:text-transform="uppercase" fo:letter-spacing="{ls(0.1, 7.5)}"'))
    s.append(pstyle("Caption", None, "Standard", "extra", para='fo:margin-top="0.12cm" fo:margin-bottom="0.3cm"',
                    txt=f'style:font-name="{F_MONO}" fo:font-size="7.5pt" fo:color="{P["secondary"]}"'))
    s.append(pstyle("Header", None, "Standard", "extra",
                    para=f'fo:line-height="100%" fo:padding-bottom="0.15cm" fo:border-bottom="{HAIR}" fo:border-top="none" fo:border-left="none" fo:border-right="none"',
                    tabs='<style:tab-stop style:position="16.5cm" style:type="right"/>',
                    txt=f'style:font-name="{F_DISPLAY}" fo:font-size="8pt" fo:font-weight="600" fo:letter-spacing="{ls(0.14, 8)}" fo:text-transform="uppercase"'))
    s.append(pstyle("Footer", None, "Standard", "extra",
                    para=f'fo:line-height="120%" fo:padding-top="0.12cm" fo:border-top="{HAIR}" fo:border-bottom="none" fo:border-left="none" fo:border-right="none"',
                    tabs='<style:tab-stop style:position="16.5cm" style:type="right"/>',
                    txt=f'style:font-name="{F_MONO}" fo:font-size="7pt" fo:color="{P["secondary"]}" fo:letter-spacing="{ls(0.06, 7)}"'))
    s.append(pstyle("Contents_20_Heading", "Contents Heading", "Heading", "index", txt='fo:font-size="12pt" fo:text-transform="uppercase"'))
    for i, ind in ((1, 0), (2, 0.6)):
        s.append(pstyle(f"Contents_20_{i}", f"Contents {i}", "Standard", "index",
                        para=f'fo:margin-left="{ind}cm" fo:margin-bottom="0.08cm"',
                        tabs=f'<style:tab-stop style:position="{16.5-ind}cm" style:type="right" style:leader-style="dotted" style:leader-text="."/>',
                        txt=('fo:font-weight="bold"' if i == 1 else "")))
    # character styles
    s.append(cstyle("TBA_20_Mono", "TBA Mono", f'style:font-name="{F_MONO}" fo:font-size="92%"'))
    s.append(cstyle("TBA_20_Accent", "TBA Accent", f'fo:color="{P["accent"]}" fo:font-weight="bold"'))
    s.append(cstyle("TBA_20_Tag", "TBA Tag", f'style:font-name="{F_MONO}" fo:font-size="85%" fo:color="{P["accent"]}" fo:text-transform="uppercase" fo:letter-spacing="0.03cm"'))
    s.append(cstyle("Strong_20_Emphasis", "Strong Emphasis", 'fo:font-weight="bold"'))
    s.append(cstyle("Internet_20_link", "Internet link", f'fo:color="{P["link"]}" style:text-underline-style="solid" style:text-underline-width="auto" style:text-underline-color="font-color"'))
    for name, (fg, bg) in PAPER_STATES.items():
        s.append(cstyle(f"TBA_20_Status_20_{name}", f"TBA Status {name}",
                        f'style:font-name="{F_MONO}" fo:font-size="85%" fo:font-weight="bold" fo:color="{fg}" fo:background-color="{bg}" fo:text-transform="uppercase"'))
    # lists
    s.append(f'''<text:list-style style:name="TBA_20_Opsomming" style:display-name="TBA Opsomming">
 <text:list-level-style-bullet text:level="1" text:style-name="TBA_20_Accent" text:bullet-char="■"><style:list-level-properties text:list-level-position-and-space-mode="label-alignment"><style:list-level-label-alignment text:label-followed-by="listtab" text:list-tab-stop-position="0.55cm" fo:text-indent="-0.45cm" fo:margin-left="0.55cm"/></style:list-level-properties><style:text-properties fo:font-size="60%"/></text:list-level-style-bullet>
 <text:list-level-style-bullet text:level="2" text:style-name="TBA_20_Accent" text:bullet-char="–"><style:list-level-properties text:list-level-position-and-space-mode="label-alignment"><style:list-level-label-alignment text:label-followed-by="listtab" text:list-tab-stop-position="1.1cm" fo:text-indent="-0.45cm" fo:margin-left="1.1cm"/></style:list-level-properties></text:list-level-style-bullet>
</text:list-style>
<text:list-style style:name="TBA_20_Nummering" style:display-name="TBA Nummering">
 <text:list-level-style-number text:level="1" text:style-name="TBA_20_Tag" style:num-suffix="" style:num-format="1"><style:list-level-properties text:list-level-position-and-space-mode="label-alignment"><style:list-level-label-alignment text:label-followed-by="listtab" text:list-tab-stop-position="0.65cm" fo:text-indent="-0.65cm" fo:margin-left="0.65cm"/></style:list-level-properties></text:list-level-style-number>
</text:list-style>''')
    # outline numbering ("1 //" before H1 and "1.2" before H2) only for reports
    if outline_numbers:
        s.append(f'''<text:outline-style style:name="Outline">
 <text:outline-level-style text:level="1" style:num-format="1" style:num-suffix="  //  " text:style-name="TBA_20_Accent"><style:list-level-properties text:list-level-position-and-space-mode="label-alignment"><style:list-level-label-alignment text:label-followed-by="nothing"/></style:list-level-properties></text:outline-level-style>
 <text:outline-level-style text:level="2" style:num-format="1" text:display-levels="2" style:num-suffix="   " text:style-name="TBA_20_Accent"><style:list-level-properties text:list-level-position-and-space-mode="label-alignment"><style:list-level-label-alignment text:label-followed-by="nothing"/></style:list-level-properties></text:outline-level-style>
</text:outline-style>''')
    return "\n".join(s)

def page_layout(name, top="1.2cm", bottom="1.0cm", header=True, footer=True, hdr_gap="0.9cm"):
    h = (f'<style:header-style><style:header-footer-properties fo:min-height="0cm" fo:margin-bottom="{hdr_gap}"/></style:header-style>'
         if header else "<style:header-style/>")
    f = ('<style:footer-style><style:header-footer-properties fo:min-height="0cm" fo:margin-top="0.6cm"/></style:footer-style>'
         if footer else "<style:footer-style/>")
    return (f'<style:page-layout style:name="{name}"><style:page-layout-properties fo:page-width="21cm" fo:page-height="29.7cm" '
            f'style:print-orientation="portrait" fo:margin-top="{top}" fo:margin-bottom="{bottom}" fo:margin-left="2.5cm" fo:margin-right="2cm" '
            f'style:num-format="1" style:writing-mode="lr-tb"/>{h}{f}</style:page-layout>')

W_AUTO = '''<style:style style:name="frImg" style:family="graphic"><style:graphic-properties style:vertical-pos="middle" style:vertical-rel="line" fo:margin-left="0cm" fo:margin-right="0.18cm" draw:stroke="none" draw:fill="none"/></style:style>
<style:style style:name="frTop" style:family="graphic"><style:graphic-properties style:vertical-pos="top" style:vertical-rel="paragraph" style:horizontal-pos="left" style:horizontal-rel="paragraph" style:wrap="none" draw:stroke="none" draw:fill="none"/></style:style>'''

STD_HEADER = (f'<style:header><text:p text:style-name="Header">{img("mark-paper.svg", 0.42)}The Black Agency'
              f'<text:tab/><text:span text:style-name="TBA_20_Accent"><text:user-field-get text:name="Classificatie">TBA // INTERN</text:user-field-get></text:span></text:p></style:header>')
STD_FOOTER = ('<style:footer><text:p text:style-name="Footer"><text:title>Titel</text:title>  ·  D7B801DD'
              '<text:tab/>PAGINA <text:page-number text:select-page="current">1</text:page-number> / <text:page-count>1</text:page-count></text:p></style:footer>')

def master(name, display, layout, header="", footer="", nxt=None):
    n = f' style:next-style-name="{nxt}"' if nxt else ""
    return (f'<style:master-page style:name="{name}" style:display-name="{display}" style:page-layout-name="{layout}"{n}>'
            f'{header}{footer}</style:master-page>')

def writer_styles_xml(masters, layouts, extra_auto="", outline=False):
    return (f'<?xml version="1.0" encoding="UTF-8"?><office:document-styles {NS}>{FONTS}'
            f'<office:styles>{writer_styles(outline)}</office:styles>'
            f'<office:automatic-styles>{W_AUTO}{layouts}{extra_auto}</office:automatic-styles>'
            f'<office:master-styles>{masters}</office:master-styles></office:document-styles>')

def writer_content(body, auto=""):
    decls = ('<text:user-field-decls><text:user-field-decl office:value-type="string" '
             'office:string-value="TBA // INTERN" text:name="Classificatie"/></text:user-field-decls>')
    return (f'<?xml version="1.0" encoding="UTF-8"?><office:document-content {NS}>{FONTS}'
            f'<office:automatic-styles>{W_AUTO}{auto}</office:automatic-styles>'
            f'<office:body><office:text>{decls}{body}</office:text></office:body></office:document-content>')

def p(style, inner=""):
    return f'<text:p text:style-name="{style}">{inner}</text:p>'

def h(level, inner):
    return f'<text:h text:style-name="Heading_20_{level}" text:outline-level="{level}">{inner}</text:h>'

def tcell(style, para_style, inner, span=1):
    sp = f' table:number-columns-spanned="{span}"' if span > 1 else ""
    return f'<table:table-cell table:style-name="{style}" office:value-type="string"{sp}>{p(para_style, inner)}</table:table-cell>'

def tbl_auto(prefix, widths_cm, total="16.5cm"):
    cols = "".join(f'<style:style style:name="{prefix}.C{i}" style:family="table-column"><style:table-column-properties style:column-width="{w}cm"/></style:style>'
                   for i, w in enumerate(widths_cm))
    return (f'<style:style style:name="{prefix}" style:family="table"><style:table-properties style:width="{total}" table:align="left" fo:margin-top="0.1cm" fo:margin-bottom="0.35cm"/></style:style>{cols}')

def cell_style(name, bg="transparent", top="none", bottom="none", pad="0.12cm", valign="top"):
    return (f'<style:style style:name="{name}" style:family="table-cell"><style:table-cell-properties fo:background-color="{bg}" '
            f'fo:padding-left="0.12cm" fo:padding-right="0.12cm" fo:padding-top="{pad}" fo:padding-bottom="{pad}" '
            f'fo:border-left="none" fo:border-right="none" fo:border-top="{top}" fo:border-bottom="{bottom}" style:vertical-align="{valign}"/></style:style>')

CELLS = (cell_style("cHead", P["surface"], bottom=RULE_INK) + cell_style("cBody", bottom=HAIR)
         + cell_style("cMetaL", pad="0.06cm") + cell_style("cMetaR", pad="0.06cm") + cell_style("cPlain", pad="0cm"))

def table(name, widths, rows, head=True):
    cols = "".join(f'<table:table-column table:style-name="{name}.C{i}"/>' for i in range(len(widths)))
    out = []
    for r, row in enumerate(rows):
        hd = head and r == 0
        cells = "".join(tcell("cHead" if hd else "cBody", "Table_20_Heading" if hd else "Table_20_Contents", c) for c in row)
        out.append(f"<table:table-row>{cells}</table:table-row>")
    if head:
        out[0] = f"<table:table-header-rows>{out[0]}</table:table-header-rows>"
    return f'<table:table table:name="{name}" table:style-name="{name}">{cols}{"".join(out)}</table:table>'

def meta_table(name, pairs, widths=(3.2, 13.3)):
    cols = "".join(f'<table:table-column table:style-name="{name}.C{i}"/>' for i in range(2))
    rows = "".join(f'<table:table-row>{tcell("cMetaL", "TBA_20_Label", k)}{tcell("cMetaR", "Table_20_Contents", v)}</table:table-row>'
                   for k, v in pairs)
    return f'<table:table table:name="{name}" table:style-name="{name}">{cols}{rows}</table:table>'

# ---------------------------------------------------------------- Brief
def build_brief():
    letterhead_auto = (tbl_auto("LH", (9.0, 7.5)) + cell_style("lhL", pad="0cm", valign="bottom") + cell_style("lhR", pad="0cm", valign="bottom")
                       + '<style:style style:name="LHname" style:family="paragraph" style:parent-style-name="Standard"><style:paragraph-properties fo:line-height="110%"/>'
                         f'<style:text-properties style:font-name="{F_DISPLAY}" fo:font-size="14pt" fo:font-weight="600" fo:letter-spacing="{ls(0.14, 14)}" fo:text-transform="uppercase"/></style:style>'
                       + '<style:style style:name="LHsub" style:family="paragraph" style:parent-style-name="Standard"><style:paragraph-properties fo:line-height="110%"/>'
                         f'<style:text-properties style:font-name="{F_MONO}" fo:font-size="7pt" fo:color="{P["secondary"]}" fo:letter-spacing="{ls(0.16, 7)}"/></style:style>'
                       + '<style:style style:name="LHaddr" style:family="paragraph" style:parent-style-name="Standard"><style:paragraph-properties fo:text-align="end" fo:line-height="125%"/>'
                         f'<style:text-properties style:font-name="{F_MONO}" fo:font-size="7.5pt" fo:color="{P["secondary"]}"/></style:style>'
                       + '<style:style style:name="LHrule" style:family="paragraph" style:parent-style-name="Standard"><style:paragraph-properties fo:margin-top="0.25cm" fo:line-height="0.05cm" '
                         f'fo:border-bottom="{RULE_ACC}" fo:border-top="none" fo:border-left="none" fo:border-right="none" fo:padding="0cm"/><style:text-properties fo:font-size="2pt"/></style:style>'
                       + '<style:style style:name="FootFirst" style:family="paragraph" style:parent-style-name="Footer"><style:paragraph-properties fo:text-align="start"/></style:style>')
    letterhead = (f'<style:header><table:table table:name="Briefhoofd" table:style-name="LH"><table:table-column table:style-name="LH.C0"/><table:table-column table:style-name="LH.C1"/>'
                  f'<table:table-row><table:table-cell table:style-name="lhL" office:value-type="string">'
                  f'<text:p text:style-name="LHname">{img("mark-paper.svg", 1.05)}<text:s/>The Black Agency</text:p>'
                  f'<text:p text:style-name="LHsub">AUTONOMOUS CYBER OPERATIONS</text:p></table:table-cell>'
                  f'<table:table-cell table:style-name="lhR" office:value-type="string">'
                  f'{p("LHaddr", ph("Straat en huisnummer"))}{p("LHaddr", ph("Postcode en plaats"))}{p("LHaddr", ph("e-mail"))}{p("LHaddr", ph("website"))}'
                  f'</table:table-cell></table:table-row></table:table>{p("LHrule")}</style:header>')
    first_footer = (f'<style:footer><text:p text:style-name="FootFirst">THE BLACK AGENCY  ·  KVK {ph("KvK-nummer")}  ·  BTW {ph("btw-nummer")}  ·  IBAN {ph("IBAN")}'
                    f'<text:tab/><text:page-number text:select-page="current">1</text:page-number> / <text:page-count>1</text:page-count></text:p></style:footer>')
    layouts = page_layout("pmLetter", top="1.0cm", hdr_gap="1.2cm") + page_layout("pmStd")
    masters = (master("TBA_20_Briefpapier", "TBA Briefpapier", "pmLetter", letterhead, first_footer, "Standard")
               + master("Standard", "Default Page Style", "pmStd", STD_HEADER, STD_FOOTER))
    styles = writer_styles_xml(masters, layouts, letterhead_auto + tbl_auto("MT", (3.2, 13.3)) + CELLS)
    auto = ('<style:style style:name="P1" style:family="paragraph" style:parent-style-name="Standard" style:master-page-name="TBA_20_Briefpapier">'
            '<style:paragraph-properties fo:margin-top="0.6cm"/></style:style>'
            '<style:style style:name="Pgap" style:family="paragraph" style:parent-style-name="Text_20_body"><style:paragraph-properties fo:margin-bottom="0.9cm"/></style:style>'
            + tbl_auto("Kenmerk", (3.2, 13.3)) + CELLS)
    body = (p("P1", '<text:span text:style-name="TBA_20_Tag">Vertrouwelijk</text:span>')
            + p("Standard", ph("Naam organisatie")) + p("Standard", "t.a.v. " + ph("Naam ontvanger"))
            + p("Standard", ph("Adres")) + p("Pgap", ph("Postcode en plaats"))
            + meta_table("Kenmerk", [("Datum", ph("Datum")), ("Ons kenmerk", f'<text:span text:style-name="TBA_20_Mono">TBA-{ph("JJJJ-NNN")}</text:span>'),
                                     ("Uw kenmerk", ph("Uw kenmerk")), ("Onderwerp", f'<text:span text:style-name="Strong_20_Emphasis">{ph("Onderwerp")}</text:span>')])
            + p("Text_20_body", f"Geachte {ph('aanhef en naam')},")
            + p("Text_20_body", ph("Begin hier met de brieftekst. Klik op een veld tussen haken om het te vervangen."))
            + p("Text_20_body", "")
            + p("Text_20_body", "Met vriendelijke groet,")
            + p("Standard", "") + p("Standard", "")
            + p("Standard", f'<text:span text:style-name="Strong_20_Emphasis">{ph("Naam")}</text:span>')
            + p("TBA_20_Klein", ph("Functie") + "  ·  The Black Agency"))
    write_odf(os.path.join(DIST, "templates", "TBA Cipher - Brief.ott"), "ott", writer_content(body, auto), styles,
              meta("TBA Brief", "Zakelijke brief"), ["mark-paper.svg"])

# ---------------------------------------------------------------- Memo
def build_memo():
    layouts = page_layout("pmStd")
    masters = master("Standard", "Default Page Style", "pmStd", STD_HEADER, STD_FOOTER)
    styles = writer_styles_xml(masters, layouts, CELLS)
    auto = tbl_auto("MemoKop", (3.2, 13.3)) + CELLS
    body = (p("TBA_20_Label", f'Memo  //  TBA-{ph("JJJJ-NNN")}')
            + p("Title", ph("Onderwerp"))
            + p("TBA_20_Lijn")
            + meta_table("MemoKop", [("Aan", ph("Ontvanger(s)")), ("Van", ph("Afzender")), ("Datum", ph("Datum")),
                                     ("Classificatie", '<text:span text:style-name="TBA_20_Accent"><text:user-field-get text:name="Classificatie">TBA // INTERN</text:user-field-get></text:span>'),
                                     ("Actie", ph("Ter info / Besluit nodig vóór …"))])
            + h(2, "Kern") + p("TBA_20_Callout", ph("Eén à twee zinnen: wat moet de lezer weten of beslissen?"))
            + h(2, "Toelichting") + p("Text_20_body", ph("Achtergrond en afwegingen."))
            + h(2, "Vervolg")
            + f'<text:list text:style-name="TBA_20_Opsomming"><text:list-item>{p("Text_20_body", ph("Actie, eigenaar, datum"))}</text:list-item>'
              f'<text:list-item>{p("Text_20_body", ph("Actie, eigenaar, datum"))}</text:list-item></text:list>')
    write_odf(os.path.join(DIST, "templates", "TBA Cipher - Memo.ott"), "ott", writer_content(body, auto), styles,
              meta("TBA Memo", "Interne memo"), ["mark-paper.svg"])

# ---------------------------------------------------------------- Rapport
def build_rapport():
    layouts = page_layout("pmStd") + page_layout("pmCover", top="2.0cm", bottom="1.6cm", header=False, footer=False)
    masters = (master("TBA_20_Omslag", "TBA Omslag", "pmCover", nxt="Standard")
               + master("Standard", "Default Page Style", "pmStd", STD_HEADER, STD_FOOTER))
    styles = writer_styles_xml(masters, layouts, CELLS, outline=True)
    auto = ('<style:style style:name="Pcover" style:family="paragraph" style:parent-style-name="Standard" style:master-page-name="TBA_20_Omslag">'
            '<style:paragraph-properties fo:margin-bottom="5.2cm"/></style:style>'
            '<style:style style:name="Pbreak" style:family="paragraph" style:parent-style-name="Standard" style:master-page-name="Standard">'
            '<style:paragraph-properties fo:break-before="page"/></style:style>'
            '<style:style style:name="Pnewpage" style:family="paragraph" style:parent-style-name="Heading_20_1"><style:paragraph-properties fo:break-before="page"/></style:style>'
            '<style:style style:name="Pdigest" style:family="paragraph" style:parent-style-name="TBA_20_Klein">'
            f'<style:paragraph-properties fo:margin-top="5.2cm"/><style:text-properties style:font-name="{F_MONO}" fo:font-size="6.5pt" fo:letter-spacing="0.03cm"/></style:style>'
            '<style:style style:name="Sect" style:family="section"><style:section-properties style:editable="false"/></style:style>'
            + tbl_auto("Omslag", (3.6, 12.9)) + tbl_auto("Bevindingen", (2.2, 7.1, 3.0, 4.2)) + tbl_auto("Status", (3.4, 13.1)) + CELLS)
    cover = (p("Pcover", img("mark-paper.svg", 3.0))
             + p("TBA_20_Label", f'Rapport  //  TBA-{ph("JJJJ-NNN")}')
             + p("Title", ph("Titel van het rapport"))
             + p("Subtitle", ph("Ondertitel of scope in één regel"))
             + p("TBA_20_Lijn")
             + meta_table("Omslag", [("Opdrachtgever", ph("Organisatie")), ("Auteur", ph("Naam")), ("Versie", ph("1.0")),
                                     ("Datum", ph("Datum")),
                                     ("Classificatie", '<text:span text:style-name="TBA_20_Accent"><text:user-field-get text:name="Classificatie">TBA // INTERN</text:user-field-get></text:span>')])
             + p("Pdigest", f"{PHRASE}<text:line-break/>SHA-256 {DIGEST}"))
    toc = (f'<text:table-of-content text:style-name="Sect" text:protected="true" text:name="Inhoud">'
           f'<text:table-of-content-source text:outline-level="2"><text:index-title-template text:style-name="Contents_20_Heading">Inhoud</text:index-title-template>'
           + "".join(f'<text:table-of-content-entry-template text:outline-level="{i}" text:style-name="Contents_20_{i}">'
                     f'<text:index-entry-chapter/><text:index-entry-text/><text:index-entry-tab-stop style:type="right" style:leader-char="."/><text:index-entry-page-number/>'
                     f'</text:table-of-content-entry-template>' for i in (1, 2))
           + '</text:table-of-content-source><text:index-body>'
             '<text:index-title text:style-name="Sect" text:name="Inhoud_Head">' + p("Contents_20_Heading", "Inhoud") + '</text:index-title>'
           + p("Contents_20_1", "Klik met rechts › Index bijwerken")
           + '</text:index-body></text:table-of-content>')
    body = (cover + p("Pbreak", "") + toc
            + f'<text:h text:style-name="Pnewpage" text:outline-level="1">Samenvatting</text:h>'
            + p("TBA_20_Callout", '<text:span text:style-name="Strong_20_Emphasis">Conclusie. </text:span>' + ph("Twee tot vier zinnen voor wie alleen deze alinea leest."))
            + p("Text_20_body", ph("Doel, aanpak en belangrijkste uitkomst."))
            + h(1, "Bevindingen")
            + h(2, "Overzicht")
            + p("Text_20_body", "Tabellen gebruiken de stijlen Table Heading en Table Contents. Status staat als tekenstijl klaar: "
                + " ".join(f'<text:span text:style-name="TBA_20_Status_20_{n}"> {n} </text:span>' for n in PAPER_STATES) + ".")
            + table("Bevindingen", (2.2, 7.1, 3.0, 4.2), [["ID", "Bevinding", "Status", "Eigenaar"],
                    [f'<text:span text:style-name="TBA_20_Mono">F-001</text:span>', ph("Beschrijving"), '<text:span text:style-name="TBA_20_Status_20_Alarm"> Alarm </text:span>', ph("Naam")],
                    [f'<text:span text:style-name="TBA_20_Mono">F-002</text:span>', ph("Beschrijving"), '<text:span text:style-name="TBA_20_Status_20_Goedkeuring"> Goedkeuring </text:span>', ph("Naam")],
                    [f'<text:span text:style-name="TBA_20_Mono">F-003</text:span>', ph("Beschrijving"), '<text:span text:style-name="TBA_20_Status_20_Nominaal"> Nominaal </text:span>', ph("Naam")]])
            + p("Caption", "Tabel 1  //  Bevindingen per ID")
            + h(2, "Technisch detail")
            + p("Text_20_body", 'Commando’s, paden en hashes in <text:span text:style-name="TBA_20_Mono">TBA Mono</text:span>; blokken in de alineastijl TBA Code:')
            + p("TBA_20_Code", "$ sha256sum rapport.pdf<text:line-break/>d7b801dde8591efc002a677126e5968b  rapport.pdf")
            + h(1, "Aanbevelingen")
            + f'<text:list text:style-name="TBA_20_Nummering">'
            + "".join(f'<text:list-item>{p("Text_20_body", ph("Aanbeveling, met eigenaar en termijn"))}</text:list-item>' for _ in range(3))
            + '</text:list>'
            + h(1, "Bijlagen") + p("Text_20_body", ph("Bronnen, methode, verklarende woordenlijst.")))
    write_odf(os.path.join(DIST, "templates", "TBA Cipher - Rapport.ott"), "ott", writer_content(body, auto), styles,
              meta("TBA Rapport", "Rapport met omslag en inhoudsopgave"), ["mark-paper.svg"])

# ---------------------------------------------------------------- Document (THE default for new Writer documents)
def build_document():
    layouts = page_layout("pmStd")
    masters = master("Standard", "Default Page Style", "pmStd", STD_HEADER, STD_FOOTER)
    styles = writer_styles_xml(masters, layouts, CELLS, outline=True)
    body = (p("TBA_20_Label", f'Document  //  TBA-{ph("JJJJ-NNN")}')
            + p("Title", ph("Titel"))
            + p("Subtitle", ph("Ondertitel, datum of versie"))
            + p("TBA_20_Lijn")
            + p("Text_20_body", ph("Begin hier. Koppen: Heading 1 tot 3. Opmaak via F11: TBA Callout, TBA Code, TBA Label, TBA Mono, TBA Status.")))
    write_odf(os.path.join(DIST, "templates", "TBA Cipher - Document.ott"), "ott", writer_content(body), styles,
              meta("", "Standaard TBA-document"), ["mark-paper.svg"])

# ---------------------------------------------------------------- Leeg (styles only)
def build_leeg():
    layouts = page_layout("pmStd", top="2.0cm", bottom="2.0cm", header=False, footer=False)
    masters = master("Standard", "Default Page Style", "pmStd")
    styles = writer_styles_xml(masters, layouts, CELLS)
    write_odf(os.path.join(DIST, "templates", "TBA Cipher - Leeg.ott"), "ott", writer_content(p("Text_20_body")), styles,
              meta("", "Leeg document met TBA-stijlen"), [])

# ================================================================ CALC
def calc_cell_style(name, display, parent="Default", txt="", cell="", para="", data=None):
    d = f' style:data-style-name="{data}"' if data else ""
    disp = f' style:display-name="{display}"' if display else ""
    return (f'<style:style style:name="{name}"{disp} style:family="table-cell" style:parent-style-name="{parent}"{d}>'
            f'<style:table-cell-properties {cell}/><style:paragraph-properties {para}/><style:text-properties {txt}/></style:style>')

def calc_styles_xml(title_text):
    numfmts = ('<number:number-style style:name="N2" number:language="nl" number:country="NL"><number:number number:decimal-places="2" number:min-decimal-places="2" number:min-integer-digits="1" number:grouping="true"/></number:number-style>'
               '<number:currency-style style:name="NEUR0" style:volatile="true" number:language="nl" number:country="NL"><number:currency-symbol number:language="nl" number:country="NL">€</number:currency-symbol><number:text> </number:text>'
               '<number:number number:decimal-places="2" number:min-decimal-places="2" number:min-integer-digits="1" number:grouping="true"/></number:currency-style>'
               '<number:currency-style style:name="NEUR" number:language="nl" number:country="NL"><number:text>-</number:text><number:currency-symbol number:language="nl" number:country="NL">€</number:currency-symbol><number:text> </number:text>'
               '<number:number number:decimal-places="2" number:min-decimal-places="2" number:min-integer-digits="1" number:grouping="true"/><style:map style:condition="value()&gt;=0" style:apply-style-name="NEUR0"/></number:currency-style>'
               '<number:date-style style:name="NDATE"><number:year number:style="long"/><number:text>-</number:text><number:month number:style="long"/><number:text>-</number:text><number:day number:style="long"/></number:date-style>'
               '<number:percentage-style style:name="NPCT" number:language="nl" number:country="NL"><number:number number:decimal-places="1" number:min-decimal-places="1" number:min-integer-digits="1"/><number:text>%</number:text></number:percentage-style>')
    hb = f"0.75pt solid {P['ink']}"
    cs = [f'<style:default-style style:family="table-cell"><style:paragraph-properties style:tab-stop-distance="1.25cm"/>'
          f'<style:text-properties style:font-name="{F_TEXT}" fo:font-size="10pt" fo:language="nl" fo:country="NL" fo:color="{P["ink"]}"/></style:default-style>',
          calc_cell_style("Default", None, parent="", cell='style:vertical-align="middle"').replace(' style:parent-style-name=""', ""),
          calc_cell_style("TBA_20_Titel", "TBA Titel", txt=f'style:font-name="{F_DISPLAY}" fo:font-size="20pt" fo:font-weight="600" fo:letter-spacing="{ls(0.06, 20)}"'),
          calc_cell_style("TBA_20_Label", "TBA Label", txt=f'style:font-name="{F_MONO}" fo:font-size="7.5pt" fo:color="{P["accent"]}" fo:letter-spacing="{ls(0.12, 7.5)}"'),
          calc_cell_style("TBA_20_Kolomkop", "TBA Kolomkop", cell=f'fo:background-color="{P["surface"]}" fo:border-bottom="{hb}" fo:padding="0.1cm" style:vertical-align="bottom"',
                          txt=f'style:font-name="{F_MONO}" fo:font-size="8pt" fo:font-weight="bold" fo:letter-spacing="{ls(0.08, 8)}"'),
          calc_cell_style("TBA_20_Tekst", "TBA Tekst", cell=f'fo:border-bottom="{HAIR}" fo:padding="0.08cm"'),
          calc_cell_style("TBA_20_Mono", "TBA Mono", "TBA_20_Tekst", txt=f'style:font-name="{F_MONO}" fo:font-size="9pt"'),
          calc_cell_style("TBA_20_Getal", "TBA Getal", "TBA_20_Mono", data="N2"),
          calc_cell_style("TBA_20_Valuta", "TBA Valuta", "TBA_20_Mono", data="NEUR"),
          calc_cell_style("TBA_20_Datum", "TBA Datum", "TBA_20_Mono", data="NDATE"),
          calc_cell_style("TBA_20_Procent", "TBA Procent", "TBA_20_Mono", data="NPCT"),
          calc_cell_style("TBA_20_Totaal", "TBA Totaal", "TBA_20_Valuta", cell=f'fo:border-top="{hb}" fo:border-bottom="2pt solid {P["accent"]}" fo:padding="0.1cm"', txt='fo:font-weight="bold"'),
          calc_cell_style("TBA_20_Notitie", "TBA Notitie", txt=f'fo:font-size="8pt" fo:color="{P["secondary"]}"', cell='fo:wrap-option="wrap"')]
    for name, (fg, bg) in PAPER_STATES.items():
        cs.append(calc_cell_style(f"TBA_20_Status_20_{name}", f"TBA Status {name}", "TBA_20_Tekst",
                                  cell=f'fo:background-color="{bg}"', para='fo:text-align="center"',
                                  txt=f'style:font-name="{F_MONO}" fo:font-size="8pt" fo:font-weight="bold" fo:color="{fg}"'))
    # dark "screen" variants for dashboards
    cs.append(calc_cell_style("TBA_20_Donker", "TBA Donker", cell=f'fo:background-color="{DARK["canvas"]}"', txt=f'fo:color="{DARK["ink"]}"'))
    cs.append(calc_cell_style("TBA_20_Donker_20_Kop", "TBA Donker Kop", "TBA_20_Donker", cell=f'fo:background-color="{DARK["surface"]}" fo:border-bottom="1pt solid {DARK["accent"]}"',
                              txt=f'style:font-name="{F_MONO}" fo:font-size="8pt" fo:font-weight="bold" fo:color="{DARK["ink"]}"'))
    hdr = (f'<style:header><style:region-left><text:p>THE BLACK AGENCY  ·  <text:sheet-name>Blad</text:sheet-name></text:p></style:region-left>'
           f'<style:region-right><text:p>TBA // INTERN</text:p></style:region-right></style:header>'
           f'<style:footer><style:region-left><text:p><text:title>{escape(title_text)}</text:title>  ·  D7B801DD</text:p></style:region-left>'
           f'<style:region-right><text:p>PAGINA <text:page-number>1</text:page-number> / <text:page-count>1</text:page-count></text:p></style:region-right></style:footer>')
    pl = ('<style:page-layout style:name="pmCalc"><style:page-layout-properties fo:page-width="29.7cm" fo:page-height="21cm" style:print-orientation="landscape" '
          'fo:margin-top="1cm" fo:margin-bottom="1cm" fo:margin-left="1.5cm" fo:margin-right="1.5cm" style:scale-to-X="1" style:scale-to-Y="0" style:print="grid"/>'
          '<style:header-style><style:header-footer-properties fo:min-height="0.6cm" fo:margin-bottom="0.3cm" '
          f'fo:border-bottom="{HAIR}" fo:padding-bottom="0.1cm"/></style:header-style>'
          f'<style:footer-style><style:header-footer-properties fo:min-height="0.6cm" fo:margin-top="0.3cm" fo:border-top="{HAIR}" fo:padding-top="0.1cm"/></style:footer-style></style:page-layout>')
    pl = pl.replace('style:print="grid"', 'style:print="objects charts drawings zero-values"')
    return (f'<?xml version="1.0" encoding="UTF-8"?><office:document-styles {NS}>{FONTS}'
            f'<office:styles>{numfmts}{"".join(cs)}</office:styles><office:automatic-styles>{pl}</office:automatic-styles>'
            f'<office:master-styles><style:master-page style:name="Default" style:page-layout-name="pmCalc">'
            f'{hdr.replace("<text:p>", "<text:p>")}</style:master-page></office:master-styles></office:document-styles>')

def c(style, value=None, kind="string", formula=None, span=1):
    sp = f' table:number-columns-spanned="{span}"' if span > 1 else ""
    f = f' table:formula="of:{escape(formula)}"' if formula else ""
    if value is None and not formula:
        return f'<table:table-cell table:style-name="{style}"{sp}/>' + ('<table:covered-table-cell/>' * (span - 1))
    if kind == "string":
        return (f'<table:table-cell table:style-name="{style}" office:value-type="string"{sp}{f}><text:p>{value}</text:p></table:table-cell>'
                + '<table:covered-table-cell/>' * (span - 1))
    if kind == "currency":
        return f'<table:table-cell table:style-name="{style}" office:value-type="currency" office:currency="EUR" office:value="{value or 0}"{f}/>'
    if kind == "date":
        return f'<table:table-cell table:style-name="{style}" office:value-type="date" office:date-value="{value}"{f}/>'
    if kind == "percentage":
        return f'<table:table-cell table:style-name="{style}" office:value-type="percentage" office:value="{value}"{f}/>'
    return f'<table:table-cell table:style-name="{style}" office:value-type="float" office:value="{value or 0}"{f}/>'

def row(cells, height=None):
    st = f' table:style-name="ro{height}"' if height else ""
    return f'<table:table-row{st}>{"".join(cells)}</table:table-row>'

def calc_doc(sheets, col_widths, title):
    autos = "".join(f'<style:style style:name="co{i}" style:family="table-column"><style:table-column-properties fo:break-before="auto" style:column-width="{w}cm"/></style:style>'
                    for i, w in enumerate(col_widths))
    autos += ''.join(f'<style:style style:name="ro{hgt}" style:family="table-row"><style:table-row-properties style:row-height="{hgt/10:.2f}cm" style:use-optimal-row-height="false"/></style:style>'
                     for hgt in (6, 12))
    autos += '<style:style style:name="ta1" style:family="table" style:master-page-name="Default"><style:table-properties table:display="true" style:writing-mode="lr-tb"/></style:style>'
    body = ""
    for name, cols, rows_xml in sheets:
        colx = "".join(f'<table:table-column table:style-name="co{ci}" table:default-cell-style-name="Default"/>' for ci in cols)
        body += f'<table:table table:name="{name}" table:style-name="ta1">{colx}{rows_xml}</table:table>'
    content = (f'<?xml version="1.0" encoding="UTF-8"?><office:document-content {NS}>{FONTS}'
               f'<office:automatic-styles>{autos}</office:automatic-styles><office:body><office:spreadsheet>{body}</office:spreadsheet></office:body></office:document-content>')
    return content, calc_styles_xml(title)

def build_calc_sheet():
    widths = [0.6, 2.6, 7.0, 3.2, 3.2, 3.0, 4.0]
    r = [row([c("Default"), c("TBA_20_Label", "TBA // REKENBLAD", span=6)], 6),
         row([c("Default"), c("TBA_20_Titel", "Overzicht", span=6)], 12),
         row([c("Default"), c("TBA_20_Notitie", "Celstijlen staan klaar onder F11: TBA Kolomkop, TBA Tekst, TBA Mono, TBA Getal, TBA Valuta, TBA Datum, TBA Procent, TBA Totaal en TBA Status *.", span=6)]),
         row([c("Default")]),
         row([c("Default"), c("TBA_20_Kolomkop", "ID"), c("TBA_20_Kolomkop", "OMSCHRIJVING"), c("TBA_20_Kolomkop", "DATUM"),
              c("TBA_20_Kolomkop", "BEDRAG"), c("TBA_20_Kolomkop", "AANDEEL"), c("TBA_20_Kolomkop", "STATUS")])]
    data = [("A-001", "Voorbeeldregel", "2026-12-01", 1250, "Nominaal"), ("A-002", "Voorbeeldregel", "2026-12-04", 860, "Goedkeuring"),
            ("A-003", "Voorbeeldregel", "2026-12-09", 2400, "Alarm"), ("A-004", "Voorbeeldregel", "2026-12-10", 395, "Onbekend")]
    for i, (idn, om, d, amt, st) in enumerate(data):
        rr = 6 + i
        r.append(row([c("Default"), c("TBA_20_Mono", idn), c("TBA_20_Tekst", om), c("TBA_20_Datum", d, "date"), c("TBA_20_Valuta", amt, "currency"),
                      c("TBA_20_Procent", None, "percentage", formula=f"=[.E{rr}]/[.E10]"), c(f"TBA_20_Status_20_{st}", st.upper())]))
    r.append(row([c("Default"), c("TBA_20_Kolomkop", "TOTAAL", span=3), c("TBA_20_Totaal", None, "currency", formula="=SUM([.E6:.E9])"),
                  c("TBA_20_Procent", None, "percentage", formula="=SUM([.F6:.F9])"), c("TBA_20_Tekst")]))
    content, styles = calc_doc([("Overzicht", range(7), "".join(r))], widths, "TBA Rekenblad")
    write_odf(os.path.join(DIST, "templates", "TBA Cipher - Rekenblad.ots"), "ots", content, styles, meta("TBA Rekenblad", "Rekenblad met TBA-celstijlen"))

def build_calc_leeg():
    content, styles = calc_doc([("Blad1", range(1), row([c("Default")]))], [2.26], "")
    write_odf(os.path.join(DIST, "templates", "TBA Cipher - Leeg.ots"), "ots", content, styles, meta("", "Leeg rekenblad met TBA-celstijlen"))

def build_calc_factuur():
    widths = [0.6, 2.4, 8.2, 2.2, 3.0, 2.0, 3.4]
    L, T, M = "TBA_20_Label", "TBA_20_Tekst", "TBA_20_Mono"
    r = [row([c("Default"), c(L, "THE BLACK AGENCY  //  AUTONOMOUS CYBER OPERATIONS", span=6)], 6),
         row([c("Default"), c("TBA_20_Titel", "FACTUUR", span=6)], 12),
         row([c("Default")]),
         row([c("Default"), c(L, "FACTUURNUMMER"), c(M, "TBA-2026-001"), c("Default"), c(L, "AAN", span=3)]),
         row([c("Default"), c(L, "FACTUURDATUM"), c("TBA_20_Datum", "2026-12-11", "date"), c("Default"), c(T, "Naam organisatie", span=3)]),
         row([c("Default"), c(L, "VERVALDATUM"), c("TBA_20_Datum", None, "date", formula="=[.C5]+14"), c("Default"), c(T, "t.a.v. naam", span=3)]),
         row([c("Default"), c(L, "UW KENMERK"), c(T, "—"), c("Default"), c(T, "Adres, postcode en plaats", span=3)]),
         row([c("Default")]),
         row([c("Default"), c("TBA_20_Kolomkop", "CODE"), c("TBA_20_Kolomkop", "OMSCHRIJVING"), c("TBA_20_Kolomkop", "AANTAL"),
              c("TBA_20_Kolomkop", "TARIEF"), c("TBA_20_Kolomkop", "BTW"), c("TBA_20_Kolomkop", "BEDRAG")])]
    lines = [("SVC-01", "Werkzaamheden (uren)", 8, 125), ("SVC-02", "Configuratie en documentatie", 1, 450), ("", "", None, None), ("", "", None, None), ("", "", None, None)]
    for i, (code, om, n, t) in enumerate(lines):
        rr = 10 + i
        r.append(row([c("Default"), c(M, code or None), c(T, om or None), c("TBA_20_Getal", n, "float") if n else c("TBA_20_Getal"),
                      c("TBA_20_Valuta", t, "currency") if t else c("TBA_20_Valuta"), c("TBA_20_Procent", 0.21, "percentage"),
                      c("TBA_20_Valuta", None, "currency", formula=f"=[.D{rr}]*[.E{rr}]")]))
    r += [row([c("Default")]),
          row([c("Default"), c("Default"), c("Default"), c("Default"), c(L, "SUBTOTAAL", span=2), c("TBA_20_Valuta", None, "currency", formula="=SUM([.G10:.G14])")]),
          row([c("Default"), c("Default"), c("Default"), c("Default"), c(L, "BTW", span=2), c("TBA_20_Valuta", None, "currency", formula="=SUMPRODUCT([.G10:.G14];[.F10:.F14])")]),
          row([c("Default"), c("Default"), c("Default"), c("Default"), c(L, "TE BETALEN", span=2), c("TBA_20_Totaal", None, "currency", formula="=[.G16]+[.G17]")]),
          row([c("Default")]),
          row([c("Default"), c("TBA_20_Notitie", "Graag binnen 14 dagen overmaken op IBAN NL00 XXXX 0000 0000 00 o.v.v. het factuurnummer. KvK 00000000 · BTW NL000000000B01.", span=6)])]
    content, styles = calc_doc([("Factuur", range(7), "".join(r))], widths, "TBA Factuur")
    write_odf(os.path.join(DIST, "templates", "TBA Cipher - Factuur.ots"), "ots", content, styles, meta("TBA Factuur", "Factuur met formules"))

# ================================================================ IMPRESS
SW, SH = 28.0, 15.75  # 16:9

def pres_styles(master, dark=True):
    t = DARK if dark else PAPER
    acc = DARK["accent"] if dark else PAPER["accent"]
    out = [f'<style:style style:name="{master}-title" style:family="presentation"><style:graphic-properties draw:stroke="none" draw:fill="none" draw:textarea-vertical-align="bottom"/>'
           f'<style:paragraph-properties fo:line-height="100%" fo:margin-bottom="0cm"/>'
           f'<style:text-properties style:font-name="{F_DISPLAY}" fo:font-size="32pt" fo:font-weight="600" fo:color="{t["ink"]}" fo:text-transform="uppercase" fo:letter-spacing="{ls(0.05, 32)}"/></style:style>',
           f'<style:style style:name="{master}-subtitle" style:family="presentation"><style:graphic-properties draw:stroke="none" draw:fill="none"/>'
           f'<style:text-properties style:font-name="{F_TEXT}" fo:font-size="18pt" fo:color="{t["secondary"]}"/></style:style>',
           f'<style:style style:name="{master}-background" style:family="presentation"><style:graphic-properties draw:stroke="none" draw:fill="solid" draw:fill-color="{t["canvas"]}"/></style:style>',
           f'<style:style style:name="{master}-backgroundobjects" style:family="presentation"><style:graphic-properties draw:shadow="hidden"/></style:style>',
           f'<style:style style:name="{master}-notes" style:family="presentation"><style:text-properties style:font-name="{F_TEXT}" fo:font-size="12pt"/></style:style>']
    sizes = [20, 17, 15, 14, 14, 14, 14, 14, 14]
    for lv in range(1, 10):
        par = f"{master}-outline{lv-1}" if lv > 1 else None
        parent = f' style:parent-style-name="{par}"' if par else ""
        out.append(f'<style:style style:name="{master}-outline{lv}" style:family="presentation"{parent}>'
                   f'<style:graphic-properties draw:stroke="none" draw:fill="none" draw:textarea-vertical-align="top"/>'
                   f'<style:paragraph-properties fo:margin-top="0.35cm" fo:margin-bottom="0.1cm" fo:line-height="120%"/>'
                   f'<style:text-properties style:font-name="{F_TEXT}" fo:font-size="{sizes[lv-1]}pt" fo:color="{t["ink"] if lv == 1 else t["secondary"]}"/></style:style>')
    return "".join(out)

def outline_list_style(name, dark=True):
    acc = DARK["accent"] if dark else PAPER["accent"]
    lv = ""
    for i in range(1, 10):
        ch = "■" if i == 1 else "–"
        lv += (f'<text:list-level-style-bullet text:level="{i}" text:bullet-char="{ch}"><style:list-level-properties text:space-before="{(i-1)*0.9:.1f}cm" text:min-label-width="0.7cm"/>'
               f'<style:text-properties fo:color="{acc}" fo:font-size="{55 if i == 1 else 100}%" style:use-window-font-color="false"/></text:list-level-style-bullet>')
    return f'<text:list-style style:name="{name}">{lv}</text:list-style>'

def frame_img(name, x, y, w, hgt=None, layer="layout"):
    hh = hgt if hgt else w * (MARK_RATIO if name.startswith("mark") else 1.0)
    return (f'<draw:frame draw:style-name="grNone" draw:layer="{layer}" svg:x="{x}cm" svg:y="{y}cm" svg:width="{w}cm" svg:height="{hh:.3f}cm">'
            f'<draw:image xlink:href="Pictures/{name}" xlink:type="simple" xlink:show="embed" xlink:actuate="onLoad"/></draw:frame>')

def frame_text(style, x, y, w, hgt, paras, cls=None, pstyle=None):
    pc = f' presentation:class="{cls}" presentation:placeholder="true"' if cls else ""
    ps = f' presentation:style-name="{pstyle}"' if pstyle else ""
    return (f'<draw:frame draw:style-name="{style}" draw:layer="layout" svg:x="{x}cm" svg:y="{y}cm" svg:width="{w}cm" svg:height="{hgt}cm"{pc}{ps}>'
            f'<draw:text-box>{paras}</draw:text-box></draw:frame>')

def rect(style, x, y, w, hgt):
    return f'<draw:rect draw:style-name="{style}" draw:layer="layout" svg:x="{x}cm" svg:y="{y}cm" svg:width="{w}cm" svg:height="{hgt}cm"/>'

def line(style, x1, y1, x2, y2):
    return f'<draw:line draw:style-name="{style}" draw:layer="layout" svg:x1="{x1}cm" svg:y1="{y1}cm" svg:x2="{x2}cm" svg:y2="{y2}cm"/>'

def build_impress():
    D = DARK
    gr = (f'<style:style style:name="grNone" style:family="graphic"><style:graphic-properties draw:stroke="none" draw:fill="none" draw:auto-grow-height="false" fo:padding="0cm"/></style:style>'
          f'<style:style style:name="grAcc" style:family="graphic"><style:graphic-properties draw:stroke="none" draw:fill="solid" draw:fill-color="{D["accent"]}"/></style:style>'
          f'<style:style style:name="grAccP" style:family="graphic"><style:graphic-properties draw:stroke="none" draw:fill="solid" draw:fill-color="{P["accent"]}"/></style:style>'
          f'<style:style style:name="grSurf" style:family="graphic"><style:graphic-properties draw:stroke="none" draw:fill="solid" draw:fill-color="{D["surface"]}"/></style:style>'
          f'<style:style style:name="grLine" style:family="graphic"><style:graphic-properties draw:stroke="solid" svg:stroke-color="{D["border"]}" svg:stroke-width="0.02cm"/></style:style>'
          f'<style:style style:name="grLineP" style:family="graphic"><style:graphic-properties draw:stroke="solid" svg:stroke-color="{P["border"]}" svg:stroke-width="0.02cm"/></style:style>')
    def tstyle(name, font, size, color, extra="", align="start"):
        return (f'<style:style style:name="{name}" style:family="paragraph"><style:paragraph-properties fo:text-align="{align}"/><style:text-properties style:font-name="{font}" fo:font-size="{size}pt" fo:color="{color}" {extra}/></style:style>')
    para = (tstyle("pBrand", F_DISPLAY, 9, D["ink"], f'fo:font-weight="600" fo:letter-spacing="{ls(0.16, 9)}"')
            + tstyle("pClass", F_MONO, 8, D["accent"], f'fo:letter-spacing="{ls(0.16, 8)}" fo:font-weight="bold"', "end")
            + tstyle("pFoot", F_MONO, 7, D["control"], f'fo:letter-spacing="{ls(0.08, 7)}"')
            + tstyle("pBrandP", F_DISPLAY, 9, P["ink"], f'fo:font-weight="600" fo:letter-spacing="{ls(0.16, 9)}"')
            + tstyle("pClassP", F_MONO, 8, P["accent"], f'fo:letter-spacing="{ls(0.16, 8)}" fo:font-weight="bold"', "end")
            + tstyle("pNum", F_MONO, 7, D["control"], f'fo:letter-spacing="{ls(0.08, 7)}"', "end")
            + tstyle("pNumP", F_MONO, 7, P["secondary"], f'fo:letter-spacing="{ls(0.08, 7)}"', "end")
            + tstyle("pFootP", F_MONO, 7, P["secondary"], f'fo:letter-spacing="{ls(0.08, 7)}"')
            + tstyle("pBig", F_DISPLAY, 120, D["accent"], 'fo:font-weight="600"')
            + tstyle("pLabel", F_MONO, 10, D["accent"], f'fo:letter-spacing="{ls(0.16, 10)}" fo:font-weight="bold"')
            + tstyle("pState", F_MONO, 13, D["ink"], f'fo:letter-spacing="{ls(0.06, 13)}"')
            + '<style:style style:name="pRight" style:family="paragraph"><style:paragraph-properties fo:text-align="end"/></style:style>')

    def chrome(dark=True):
        sfx = "" if dark else "P"
        mk = "micro-dark.svg" if dark else "micro-paper.svg"
        return (frame_img(mk, 1.2, 0.75, 0.55, 0.55, "backgroundobjects")
                + frame_text("grNone", 1.95, 0.72, 10, 0.6, f'<text:p text:style-name="pBrand{sfx}">THE BLACK AGENCY</text:p>').replace('draw:layer="layout"', 'draw:layer="backgroundobjects"')
                + frame_text("grNone", SW - 11.2, 0.72, 10, 0.6, f'<text:p text:style-name="pClass{sfx}"><text:span>TBA // INTERN</text:span></text:p>').replace('<text:p text:style-name="pClass', '<text:p text:style-name="pClass').replace('draw:layer="layout"', 'draw:layer="backgroundobjects"')
                + line("grLine" if dark else "grLineP", 1.2, SH - 1.15, SW - 1.2, SH - 1.15).replace('draw:layer="layout"', 'draw:layer="backgroundobjects"')
                + frame_text("grNone", 1.2, SH - 1.0, 16, 0.55, f'<text:p text:style-name="pFoot{sfx}">{PHRASE}  ·  D7B801DD</text:p>').replace('draw:layer="layout"', 'draw:layer="backgroundobjects"')
                + frame_text("grNone", SW - 5.2, SH - 1.0, 4, 0.55, f'<text:p text:style-name="pNum{sfx}"><text:page-number>&lt;nummer&gt;</text:page-number></text:p>').replace('draw:layer="layout"', 'draw:layer="backgroundobjects"'))

    def ph_title(m, x, y, w, hgt):
        return f'<draw:frame presentation:style-name="{m}-title" draw:layer="layout" svg:x="{x}cm" svg:y="{y}cm" svg:width="{w}cm" svg:height="{hgt}cm" presentation:class="title" presentation:placeholder="true"><draw:text-box/></draw:frame>'

    def ph_outline(m, x, y, w, hgt):
        return f'<draw:frame presentation:style-name="{m}-outline1" draw:layer="layout" svg:x="{x}cm" svg:y="{y}cm" svg:width="{w}cm" svg:height="{hgt}cm" presentation:class="outline" presentation:placeholder="true"><draw:text-box/></draw:frame>'

    masters_def = {
        "TBA-Titel": ("dpDark", frame_img("seal-redline.svg", SW - 12.2, 1.9, 11.0) + rect("grAcc", 1.2, 9.6, 2.4, 0.12)
                      + frame_text("grNone", 1.2, 13.3, 20, 0.6, f'<text:p text:style-name="pFoot">{PHRASE}  ·  SHA-256 {DIGEST[:16]}…</text:p>').replace('draw:layer="layout"', 'draw:layer="backgroundobjects"')
                      + ph_title("TBA-Titel", 1.2, 4.2, 14.5, 5.2) + ph_outline("TBA-Titel", 1.2, 10.0, 14.5, 2.4)),
        "TBA-Inhoud": ("dpDark", chrome() + ph_title("TBA-Inhoud", 1.2, 1.8, SW - 2.4, 2.2) + ph_outline("TBA-Inhoud", 1.2, 4.4, SW - 2.4, 9.6)),
        "TBA-Sectie": ("dpDark", rect("grSurf", 0, 0, 9.0, SH) + rect("grAcc", 9.0, 0, 0.12, SH) + chrome()
                       + ph_title("TBA-Sectie", 10.4, 5.0, SW - 11.6, 4.2) + ph_outline("TBA-Sectie", 10.4, 9.4, SW - 11.6, 3.0)),
        "TBA-Papier": ("dpPaper", chrome(False) + ph_title("TBA-Papier", 1.2, 1.8, SW - 2.4, 2.2) + ph_outline("TBA-Papier", 1.2, 4.4, SW - 2.4, 9.6)),
    }
    dp = (f'<style:style style:name="dpDark" style:family="drawing-page"><style:drawing-page-properties draw:background-size="full" draw:fill="solid" draw:fill-color="{D["canvas"]}" presentation:display-footer="true" presentation:display-page-number="true" presentation:display-date-time="false"/></style:style>'
          f'<style:style style:name="dpPaper" style:family="drawing-page"><style:drawing-page-properties draw:background-size="full" draw:fill="solid" draw:fill-color="{P["canvas"]}" presentation:display-footer="true" presentation:display-page-number="true" presentation:display-date-time="false"/></style:style>')
    pres = "".join(pres_styles(m, dark=(m != "TBA-Papier")) for m in masters_def)
    lists = outline_list_style("LDark") + outline_list_style("LPaper", False)
    # attach list style to outline1 of each master
    for m in masters_def:
        lname = "LPaper" if m == "TBA-Papier" else "LDark"
        acc = P["accent"] if m == "TBA-Papier" else D["accent"]
        lvl = "".join(f'<text:list-level-style-bullet text:level="{i}" text:bullet-char="{"■" if i == 1 else "–"}"><style:list-level-properties text:space-before="{(i-1)*0.9:.1f}cm" text:min-label-width="0.7cm"/>'
                      f'<style:text-properties fo:color="{acc}" fo:font-size="{55 if i == 1 else 100}%" style:use-window-font-color="false"/></text:list-level-style-bullet>' for i in range(1, 10))
        pres = pres.replace(f'<style:style style:name="{m}-outline1" style:family="presentation">',
                            f'<style:style style:name="{m}-outline1" style:family="presentation">'
                            f'<style:graphic-properties><text:list-style style:name="{lname}{m[4:]}">{lvl}</text:list-style></style:graphic-properties>', 1)
    page_layout_p = (f'<style:page-layout style:name="PM1"><style:page-layout-properties fo:margin-top="0cm" fo:margin-bottom="0cm" fo:margin-left="0cm" fo:margin-right="0cm" '
                     f'fo:page-width="{SW}cm" fo:page-height="{SH}cm" style:print-orientation="landscape"/></style:page-layout>')
    masters_xml = "".join(f'<style:master-page style:name="{m}" style:page-layout-name="PM1" draw:style-name="{d}">{shapes}'
                          f'<presentation:notes style:page-layout-name="PM1"/></style:master-page>' for m, (d, shapes) in masters_def.items())
    styles = (f'<?xml version="1.0" encoding="UTF-8"?><office:document-styles {NS}>{FONTS}'
              f'<office:styles>{pres}{lists}<style:default-style style:family="graphic"><style:graphic-properties svg:stroke-color="{D["border"]}" draw:fill-color="{D["surface"]}"/>'
              f'<style:text-properties style:font-name="{F_TEXT}" fo:language="nl" fo:country="NL"/></style:default-style></office:styles>'
              f'<office:automatic-styles>{page_layout_p}{dp}{gr}{para}</office:automatic-styles>'
              f'<office:master-styles><draw:layer-set><draw:layer draw:name="layout"/><draw:layer draw:name="background"/><draw:layer draw:name="backgroundobjects"/>'
              f'<draw:layer draw:name="controls"/><draw:layer draw:name="measurelines"/></draw:layer-set>{masters_xml}</office:master-styles></office:document-styles>')

    def slide(name, m, title_xml, outline_xml="", extra="", tpos=None, opos=None):
        tx, ty, tw, th = tpos
        s = (f'<draw:page draw:name="{name}" draw:master-page-name="{m}" draw:style-name="{masters_def[m][0]}">'
             f'<draw:frame presentation:style-name="{m}-title" draw:layer="layout" svg:x="{tx}cm" svg:y="{ty}cm" svg:width="{tw}cm" svg:height="{th}cm" presentation:class="title">'
             f'<draw:text-box>{title_xml}</draw:text-box></draw:frame>')
        if outline_xml:
            ox, oy, ow, oh = opos
            s += (f'<draw:frame presentation:style-name="{m}-outline1" draw:layer="layout" svg:x="{ox}cm" svg:y="{oy}cm" svg:width="{ow}cm" svg:height="{oh}cm" presentation:class="outline">'
                  f'<draw:text-box>{outline_xml}</draw:text-box></draw:frame>')
        return s + extra + '<presentation:notes draw:style-name="dpDark"/></draw:page>'

    def bullets(items):
        return "<text:list>" + "".join(f"<text:list-item><text:p>{escape(i)}</text:p></text:list-item>" for i in items) + "</text:list>"

    POS = {"TBA-Titel": ((1.2, 4.2, 14.5, 5.2), (1.2, 10.0, 14.5, 2.4)),
           "TBA-Inhoud": ((1.2, 1.8, SW - 2.4, 2.2), (1.2, 4.4, SW - 2.4, 9.6)),
           "TBA-Sectie": ((10.4, 5.0, SW - 11.6, 4.2), (10.4, 9.4, SW - 11.6, 3.0)),
           "TBA-Papier": ((1.2, 1.8, SW - 2.4, 2.2), (1.2, 4.4, SW - 2.4, 9.6))}
    states = "".join(
        rect("grNone", 1.2, 4.6 + i * 1.6, 0.0, 0.0).replace("<draw:rect", f'<draw:rect draw:style-name="grNone"').replace('draw:style-name="grNone" draw:style-name="grNone"', 'draw:style-name="grNone"')
        if False else
        f'<draw:rect draw:style-name="st{i}" draw:layer="layout" svg:x="1.2cm" svg:y="{4.75 + i * 1.75:.2f}cm" svg:width="0.35cm" svg:height="0.35cm"/>'
        + frame_text("grNone", 2.0, 4.5 + i * 1.75, 20, 0.9, f'<text:p text:style-name="pState">{escape(n.upper())}  <text:span text:style-name="tDim">·  {s}</text:span></text:p>')
        for i, (n, s) in enumerate([(a, b) for a, b in [("Nominal", "steady"), ("Inference active", "running"), ("Approval required", "waiting"), ("Alert", "action needed"), ("Unknown / Offline", "no reading")]]))
    st_auto = "".join(f'<style:style style:name="st{i}" style:family="graphic"><style:graphic-properties draw:stroke="none" draw:fill="solid" draw:fill-color="{col}"/></style:style>'
                      for i, (_, col) in enumerate(STATES))
    st_auto += f'<style:style style:name="tDim" style:family="text"><style:text-properties fo:color="{D["control"]}"/></style:style>'
    slides = (slide("Titel", "TBA-Titel", "<text:p>Titel van de presentatie</text:p>", "<text:p>Ondertitel  ·  datum</text:p>", tpos=POS["TBA-Titel"][0], opos=POS["TBA-Titel"][1])
              + slide("Agenda", "TBA-Inhoud", "<text:p>Agenda</text:p>", bullets(["Situatie", "Bevindingen", "Besluiten", "Vervolg"]), tpos=POS["TBA-Inhoud"][0], opos=POS["TBA-Inhoud"][1])
              + slide("Sectie", "TBA-Sectie", "<text:p>Bevindingen</text:p>", "<text:p>Korte inleiding van dit hoofdstuk.</text:p>",
                      extra=frame_text("grNone", 1.2, 4.0, 7.0, 5.0, '<text:p text:style-name="pBig">01</text:p>'), tpos=POS["TBA-Sectie"][0], opos=POS["TBA-Sectie"][1])
              + slide("Inhoud", "TBA-Inhoud", "<text:p>Kernboodschap in één regel</text:p>",
                      "<text:list><text:list-item><text:p>Eerste punt</text:p><text:list><text:list-item><text:p>Toelichting op tweede niveau</text:p></text:list-item></text:list></text:list-item>"
                      "<text:list-item><text:p>Tweede punt</text:p></text:list-item><text:list-item><text:p>Derde punt</text:p></text:list-item></text:list>",
                      tpos=POS["TBA-Inhoud"][0], opos=POS["TBA-Inhoud"][1])
              + slide("Status", "TBA-Inhoud", "<text:p>Statuskleuren</text:p>", extra=states, tpos=POS["TBA-Inhoud"][0])
              + slide("Papier", "TBA-Papier", "<text:p>Lichte variant voor print</text:p>", bullets(["Gebruik master TBA-Papier voor hand-outs en PDF’s die geprint worden", "Wissel per dia via Dia › Diamodel wijzigen"]),
                      tpos=POS["TBA-Papier"][0], opos=POS["TBA-Papier"][1])
              + slide("Einde", "TBA-Titel", "<text:p>Vragen</text:p>", "<text:p>naam@domein  ·  TBA // INTERN</text:p>", tpos=POS["TBA-Titel"][0], opos=POS["TBA-Titel"][1]))
    content = (f'<?xml version="1.0" encoding="UTF-8"?><office:document-content {NS}>{FONTS}<office:automatic-styles>{gr}{para}{st_auto}{dp}</office:automatic-styles>'
               f'<office:body><office:presentation>{slides}</office:presentation></office:body></office:document-content>')
    write_odf(os.path.join(DIST, "templates", "TBA Cipher - Presentatie.otp"), "otp", content, styles,
              meta("TBA Presentatie", "16:9 presentatie, donker met lichte printmaster"), ["micro-dark.svg", "micro-paper.svg", "seal-redline.svg"])
    # Start deck: the default for new presentations (title slide + one content slide, same masters)
    start = (slide("Titel", "TBA-Titel", "<text:p>Titel van de presentatie</text:p>", "<text:p>Ondertitel  ·  datum</text:p>", tpos=POS["TBA-Titel"][0], opos=POS["TBA-Titel"][1])
             + slide("Inhoud", "TBA-Inhoud", "<text:p>Kernboodschap in één regel</text:p>", bullets(["Eerste punt"]), tpos=POS["TBA-Inhoud"][0], opos=POS["TBA-Inhoud"][1]))
    content2 = content.replace(slides, start)
    write_odf(os.path.join(DIST, "templates", "TBA Cipher - Presentatie start.otp"), "otp", content2, styles,
              meta("", "Standaard startdeck"), ["micro-dark.svg", "micro-paper.svg", "seal-redline.svg"])

# ================================================================ palette, colour scheme, extension
def build_palette():
    cols = [("TBA Papier Ink", P["ink"]), ("TBA Papier Secundair", P["secondary"]), ("TBA Papier Rand", P["border"]),
            ("TBA Papier Control", P["control"]), ("TBA Papier Vlak", P["surface"]), ("TBA Papier Hover", P["hover"]),
            ("TBA Papier Accent", P["accent"]), ("TBA Papier Link", P["link"]), ("TBA Papier Alert", P["alert"]), ("TBA Wit", "#FFFFFF"),
            ("TBA Canvas", DARK["canvas"]), ("TBA Surface", DARK["surface"]), ("TBA Hover", DARK["hover"]), ("TBA Border", DARK["border"]),
            ("TBA Control", DARK["control"]), ("TBA Secondary", DARK["secondary"]), ("TBA Ink", DARK["ink"]), ("TBA Focus", DARK["focus"]),
            ("TBA Link", DARK["link"]), ("TBA Alert", DARK["alert"])]
    cols += [(f"TBA Accent {k}", v) for k, v in ACCENTS.items()]
    cols += [(f"TBA Status {k}", v) for k, v in STATES]
    cols += [(f"TBA Status {k} (papier)", fg) for k, (fg, bg) in PAPER_STATES.items()]
    cols += [(f"TBA Status {k} (papier vlak)", bg) for k, (fg, bg) in PAPER_STATES.items()]
    body = "\n".join(f' <draw:color draw:name="{escape(n)}" draw:color="{v.lower()}"/>' for n, v in cols)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<ooo:color-table xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
           'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" xmlns:xlink="http://www.w3.org/1999/xlink" '
           'xmlns:svg="http://www.w3.org/2000/svg" xmlns:ooo="http://openoffice.org/2004/office">\n' + body + "\n</ooo:color-table>\n")
    os.makedirs(os.path.join(DIST, "palette"), exist_ok=True)
    with open(os.path.join(DIST, "palette", "TBA-Cipher.soc"), "w", encoding="utf-8") as f:
        f.write(xml)
    return len(cols)

def rgb(hexv):
    return str(int(hexv[1:], 16))

def colour_scheme_xcu():
    D = DARK
    entries = {"DocColor": None, "AppBackground": D["canvas"], "DocBoundaries": D["border"], "ObjectBoundaries": D["control"],
               "TableBoundaries": D["control"], "Links": "#00546A", "LinksVisited": "#5B2A86", "Shadow": D["surface"],
               "CalcGrid": "#C9CED6", "CalcPageBreak": D["accent"], "WriterSectionBoundaries": D["control"],
               "WriterHeaderFooterMark": D["accent"], "WriterPageBreaks": D["accent"], "WriterTextGrid": D["control"],
               "WriterFieldShadings": "#E2E9F0", "WriterIdxShadings": "#E2E9F0", "Spell": D["accent"], "Grammar": "#2F6FD6"}
    nodes = []
    for k, v in entries.items():
        if v is None:
            nodes.append(f'<node oor:name="{k}"/>')
        else:
            nodes.append(f'<node oor:name="{k}"><prop oor:name="Color"><value>{rgb(v)}</value></prop></node>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<oor:component-data xmlns:oor="http://openoffice.org/2001/registry" '
            'xmlns:xs="http://www.w3.org/2001/XMLSchema" oor:name="UI" oor:package="org.openoffice.Office">\n'
            '<node oor:name="ColorScheme"><node oor:name="ColorSchemes">\n'
            f'<node oor:name="TBA Cipher" oor:op="replace">{"".join(nodes)}</node>\n'
            '</node></node></oor:component-data>\n')

PATHS_XCU = '''<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" oor:name="Paths" oor:package="org.openoffice.Office">
 <node oor:name="Paths">
  <node oor:name="Template" oor:op="fuse"><node oor:name="InternalPaths"><node oor:name="%origin%/template" oor:op="fuse"/></node></node>
  <node oor:name="Palette" oor:op="fuse"><node oor:name="InternalPaths"><node oor:name="%origin%/palette" oor:op="fuse"/></node></node>
 </node>
</oor:component-data>
'''

def fonts_xcus():
    """Brand fonts as LibreOffice defaults for NEW documents (Writer, Calc, Impress)."""
    sans = f"{F_TEXT};Liberation Sans;DejaVu Sans;Arial;SansSerif"
    head = f"{F_DISPLAY};Oxanium;DejaVu Sans Condensed;{F_TEXT};SansSerif"
    mono = f"{F_MONO};Iosevka;JetBrains Mono;DejaVu Sans Mono;Liberation Mono;Monospaced"
    vcl_props = {"LATIN_TEXT": sans, "LATIN_HEADING": head, "LATIN_PRESENTATION": sans,
                 "LATIN_SPREADSHEET": sans, "LATIN_FIXED": mono}
    vcl = ('<?xml version="1.0" encoding="UTF-8"?>\n<oor:component-data xmlns:oor="http://openoffice.org/2001/registry" '
           'xmlns:xs="http://www.w3.org/2001/XMLSchema" oor:name="VCL" oor:package="org.openoffice">\n<node oor:name="DefaultFonts">'
           '<node oor:name="en" oor:op="fuse">'
           + "".join(f'<prop oor:name="{k}" oor:type="xs:string" oor:op="fuse"><value>{escape(v)}</value></prop>' for k, v in vcl_props.items())
           + '</node></node></oor:component-data>\n')
    wr = {"Standard": F_TEXT, "Heading": F_DISPLAY, "List": F_TEXT, "Caption": F_TEXT, "Index": F_TEXT}
    writer = ('<?xml version="1.0" encoding="UTF-8"?>\n<oor:component-data xmlns:oor="http://openoffice.org/2001/registry" '
              'xmlns:xs="http://www.w3.org/2001/XMLSchema" oor:name="Writer" oor:package="org.openoffice.Office">\n<node oor:name="DefaultFont">'
              + "".join(f'<prop oor:name="{k}" oor:op="fuse"><value>{v}</value></prop>' for k, v in wr.items())
              + '</node></oor:component-data>\n')
    return vcl, writer

DEFAULTS_XCU = """<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" oor:name="Setup" oor:package="org.openoffice">
 <node oor:name="Office"><node oor:name="Factories">
  <node oor:name="com.sun.star.text.TextDocument" oor:op="fuse"><prop oor:name="ooSetupFactoryTemplateFile" oor:op="fuse"><value>$(user)/config/tba-cipher/TBA Cipher - Document.ott</value></prop></node>
  <node oor:name="com.sun.star.presentation.PresentationDocument" oor:op="fuse"><prop oor:name="ooSetupFactoryTemplateFile" oor:op="fuse"><value>$(user)/config/tba-cipher/TBA Cipher - Presentatie start.otp</value></prop></node>
  <node oor:name="com.sun.star.sheet.SpreadsheetDocument" oor:op="fuse"><prop oor:name="ooSetupFactoryTemplateFile" oor:op="fuse"><value>$(user)/config/tba-cipher/TBA Cipher - Leeg.ots</value></prop></node>
 </node></node>
</oor:component-data>
"""

def build_oxt():
    desc = f'''<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:d="http://openoffice.org/extensions/description/2006">
 <identifier value="agency.theblack.cipher.libreoffice"/>
 <version value="{VERSION}"/>
 <display-name><name lang="nl">TBA // Cipher huisstijl</name><name lang="en">TBA // Cipher house style</name></display-name>
 <publisher><name xlink:href="https://github.com/WezzSide" lang="en">The Black Agency</name></publisher>
 <dependencies><d:OpenOffice.org-minimal-version value="4.0" d:name="OpenOffice.org 4.0"/></dependencies>
 <icon><default xlink:href="icon.png"/></icon>
 <extension-description><src lang="nl" xlink:href="description-nl.txt"/></extension-description>
</description>
'''
    manifest = '''<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
 <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="Paths.xcu"/>
 <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="ColorScheme.xcu"/>
 <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="FontsVCL.xcu"/>
 <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="FontsWriter.xcu"/>
 <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="Defaults.xcu"/>
</manifest:manifest>
'''
    out = os.path.join(DIST, "TBA-Cipher.oxt")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("description.xml", desc)
        z.writestr("description-nl.txt", "Sjablonen (brief, memo, rapport, rekenblad, factuur, presentatie), kleurenpalet TBA-Cipher, het applicatiekleurschema 'TBA Cipher' en de TBA-fonts als standaard voor nieuwe documenten.")
        z.writestr("META-INF/manifest.xml", manifest)
        z.writestr("Paths.xcu", PATHS_XCU)
        z.writestr("ColorScheme.xcu", colour_scheme_xcu())
        vcl, wr = fonts_xcus()
        z.writestr("FontsVCL.xcu", vcl); z.writestr("FontsWriter.xcu", wr)
        z.writestr("Defaults.xcu", DEFAULTS_XCU)
        z.write(os.path.join(DIST, "palette", "TBA-Cipher.soc"), "palette/TBA-Cipher.soc")
        for fn in sorted(os.listdir(os.path.join(DIST, "templates"))):
            z.write(os.path.join(DIST, "templates", fn), f"template/TBA Cipher/{fn}")
        icon = os.path.join(HERE, "icon.png")
        if os.path.exists(icon):
            z.write(icon, "icon.png")
    return out

if __name__ == "__main__":
    import sys
    if "--oxt" in sys.argv:  # repackage after finalize.py
        print(build_oxt()); raise SystemExit
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    build_brief(); build_memo(); build_rapport(); build_leeg(); build_document()
    build_calc_sheet(); build_calc_factuur(); build_calc_leeg()
    build_impress()
    n = build_palette()
    with open(os.path.join(DIST, "ColorScheme.xcu"), "w", encoding="utf-8") as f:
        f.write(colour_scheme_xcu())
    oxt = build_oxt()
    print(f"templates: {sorted(os.listdir(os.path.join(DIST, 'templates')))}")
    print(f"palette colours: {n}; extension: {os.path.basename(oxt)}")
