#!/usr/bin/env python3
"""Builds the day-cycle wallpaper: four moods of Void Black plus a GNOME slideshow XML.
Usage: wallpaper-day.py <source.png | folder with void-black-vector-*.png> <out-dir>
Given a folder, the variant that fits the first connected display is used."""
import sys
from pathlib import Path
from PIL import Image, ImageEnhance


def variant():
    """4k, 16x10, ultrawide or portrait, from the preferred mode of the first connected display."""
    for status in sorted(Path("/sys/class/drm").glob("card*-*/status")):
        modes = (status.parent / "modes").read_text().split()
        if status.read_text().strip() == "connected" and modes:
            w, h = (int(v) for v in modes[0].rstrip("i").split("x"))
            ratio = w / h
            if ratio < 1: return "portrait"
            if ratio > 2.1: return "ultrawide"
            return "16x10" if abs(ratio - 1.6) < 0.04 else "4k"
    return "4k"


src, out = Path(sys.argv[1]), Path(sys.argv[2])
if src.is_dir():
    src = src / f"void-black-vector-{variant()}.png"
out.mkdir(parents=True, exist_ok=True)
base = Image.open(src).convert("RGB")

def red_boost(im, k):
    r, g, b = im.split()
    return Image.merge("RGB", (r.point(lambda v: min(255, int(v * k))), g, b))

moods = {
    "night": ImageEnhance.Brightness(base).enhance(0.5),
    "dawn": ImageEnhance.Brightness(base).enhance(0.8),
    "day": base,
    "dusk": red_boost(ImageEnhance.Brightness(base).enhance(1.05), 1.2),
}
for name, im in moods.items():
    # level 9 (optimize) took two CPU minutes for four 4K images at first login and saved about 10 %
    im.save(out / f"{name}.png", compress_level=4)

# (mood, static seconds, then cross-fade seconds into the next mood); starts at 00:00, sums to 24 h
plan = [("night", 6, 1), ("dawn", 2, 1), ("day", 7, 1), ("dusk", 3, 1), ("night", 2, 0)]
order = [p[0] for p in plan] + ["night"]
xml = ["<background>", "  <starttime><year>2026</year><month>1</month><day>1</day>"
       "<hour>0</hour><minute>0</minute><second>0</second></starttime>"]
for i, (mood, stay, fade) in enumerate(plan):
    f = out / f"{mood}.png"
    xml.append(f"  <static><duration>{stay * 3600}.0</duration><file>{f}</file></static>")
    if fade:
        xml.append(f"  <transition type=\"overlay\"><duration>{fade * 3600}.0</duration>"
                   f"<from>{f}</from><to>{out / (order[i + 1] + '.png')}</to></transition>")
xml.append("</background>")
assert sum(s + t for _, s, t in plan) == 24
(out / "void-black-day.xml").write_text("\n".join(xml) + "\n")
print(out / "void-black-day.xml")
