#!/usr/bin/env python3
"""Drop-in replacements for the images of the Pulse Plymouth theme (graphics brief §4.3, build 1.3 item D1).

Every text image is reset in the TBA // OS lettering at its original pixel size, so the theme script
needs no change. The other images keep their drawing and move from the legacy red to Virtu Red.
Nothing is installed: the files land next to this script, with the same names as in
system/plymouth/tba-void-pulse.

  build_plymouth.py            write the PNGs here
"""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SOURCE = REPO / "system/plymouth/tba-void-pulse"
sys.path.insert(0, str(HERE.parent / "logotype"))
import build_logotype as lt  # noqa: E402

C = {k: v["value"] for k, v in json.loads((REPO / "tokens.json").read_text())["colors"].items()}
WHITE, RED, GREEN = C["muted_white"], C["virtu_red"], C["night_green"]
MUTED, DIM, FAINT = C["text_muted"], C["text_dim"], C["non_text"]
STAGES = ["KERNEL HANDSHAKE", "VAULT DECRYPTION", "MOUNTING VOLUMES", "STARTING SERVICES", "LOADING AGENTS",
          "ESTABLISHING SIGNAL"]
# name: (text, colour); "TBA // OS" is the logotype itself
TEXT = {
    "tagline": ("THE BLACK AGENCY", MUTED),
    "lock-title": ("VAULT LOCKED", RED),
    "lock-sub": ("ENTER PASSPHRASE TO DECRYPT", MUTED),
    "mode-firmware": ("UPGRADING FIRMWARE", WHITE), "mode-reboot": ("REBOOTING", WHITE),
    "mode-resume": ("RESUMING SESSION", WHITE), "mode-shutdown": ("POWERING DOWN", WHITE),
    "mode-updates": ("INSTALLING UPDATES", WHITE), "mode-upgrade": ("UPGRADING SYSTEM", WHITE),
    "mode-sub": ("STAND BY · DO NOT POWER OFF", MUTED),
    "hud-br": ("ZORIN OS 18 · VOID BLACK", DIM), "hud-tl": ("TBA//OS · SECURE BOOT CHANNEL", DIM),
    "busy": ("[ BUSY ]", RED), "ok": ("[ OK ]", GREEN), "wait": ("[ WAIT ]", DIM),
    **{f"stage-{i}": (t, DIM) for i, t in enumerate(STAGES)},
    **{f"stage-active-{i}": (t, WHITE) for i, t in enumerate(STAGES)},
    **{f"stage-id-{i}": (f"0X0{i + 1}", FAINT) for i in range(6)},
}


def set_text(text, colour, size):
    """Largest pixel-fitted setting of text that fits the canvas, centred vertically and flush left."""
    width, height = size
    for cap in range(min(height - 4, 20), 5, -1):
        spec = lt.Spec(h=float(cap), stem=float(max(1, round(cap * 0.17))), snap=True, stencil=False)
        items, w = lt.layout_text(spec, text)
        if w <= width:
            break
    glyphs = lt.raster(items, w, spec, lambda ch: colour, ss=4)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(glyphs.crop((0, 0, min(glyphs.width, width), min(glyphs.height, height))),
                           (0, (height - cap) // 2))
    return canvas, cap


def wordmark(size):
    width, height = size
    spec = lt.Spec()
    items, w = lt.layout(spec)
    scale = min(width / w, (height - 8) / lt.H)
    glyphs = lt.raster(items, w, spec, lambda ch: RED if ch == "/" else WHITE, scale=scale)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(glyphs.crop((0, 0, min(glyphs.width, width), min(glyphs.height, height))),
                           ((width - round(w * scale)) // 2, (height - round(lt.H * scale)) // 2))
    return canvas


def recolour(im):
    """Move the legacy red (255, 26, 26) family to Virtu Red, keeping brightness and alpha."""
    r1, g1, b1 = (int(RED[i:i + 2], 16) for i in (1, 3, 5))
    out = im.convert("RGBA")
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a and r > 1.5 * max(g, b) + 10:           # red, not white, grey or the glitch's cyan
                px[x, y] = (r * r1 // 255, r * g1 // 255, r * b1 // 255, a)
    return out


def main():
    report = {}
    for source in sorted(SOURCE.glob("*.png")):
        name, size = source.stem, Image.open(source).size
        if name == "wordmark":
            image = wordmark(size)
        elif name in TEXT:
            image, report[name] = set_text(*TEXT[name], size)
        else:
            image = recolour(Image.open(source))
        assert image.size == size, name
        image.save(HERE / source.name, optimize=True)
    total = sum(p.stat().st_size for p in HERE.glob("*.png"))
    print(f"{len(list(HERE.glob('*.png')))} images, {total / 1024:.0f} KiB; cap heights:", sorted(set(report.values())))
    print("smallest text:", sorted(report.items(), key=lambda kv: kv[1])[:4])


if __name__ == "__main__":
    main()
