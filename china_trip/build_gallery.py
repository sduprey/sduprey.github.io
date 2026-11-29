#!/usr/bin/env python3
"""Rebuild the China trip photo wall in china_trip/index.html from china_trip/order.txt.

order.txt format (one item per line):
    # Chapter title        -> a new chapter
    photo20_02.jpg         -> a photo (file in china_trip/full/ and china_trip/thumbs/)
Blank lines are ignored. Photos not listed are not shown.

Usage (from the repo root):  python3 china_trip/build_gallery.py
"""
import html
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "index.html")
ORDER = os.path.join(HERE, "order.txt")
START = "<!-- GALLERY START -->\n"
END = "<!-- GALLERY END -->"


def jpeg_size(path):
    """Return (width, height) of a JPEG without external libraries."""
    with open(path, "rb") as f:
        f.read(2)
        while True:
            marker, = struct.unpack(">H", f.read(2))
            length, = struct.unpack(">H", f.read(2))
            if 0xFFC0 <= marker <= 0xFFCF and marker not in (0xFFC4, 0xFFC8, 0xFFCC):
                f.read(1)
                h, w = struct.unpack(">HH", f.read(4))
                return w, h
            f.read(length - 2)


chapters = []
missing = []
for raw in open(ORDER, encoding="utf-8"):
    line = raw.strip()
    if not line:
        continue
    if line.startswith("#"):
        chapters.append((line.lstrip("#").strip(), []))
    elif os.path.exists(os.path.join(HERE, "thumbs", line)):
        if not chapters:
            chapters.append(("", []))
        chapters[-1][1].append(line)
    else:
        missing.append(line)

if missing:
    print("Unknown photos (skipped):", ", ".join(missing), file=sys.stderr)

out = []
for title, photos in chapters:
    if not photos:
        continue
    t = html.escape(title)
    out.append("        <section>\n")
    if title:
        out.append(f"            <h2>{t}</h2>\n")
    out.append('            <div class="wall">\n')
    for p in photos:
        w, h = jpeg_size(os.path.join(HERE, "thumbs", p))
        r = w / h
        q = html.escape(p, quote=True)
        out.append(
            f'                <a href="full/{q}" style="flex-grow:{r * 100:.0f};flex-basis:{r * 180:.0f}px">'
            f'<img src="thumbs/{q}" alt="{t}" width="{w}" height="{h}" loading="lazy"></a>\n'
        )
    out.append("            </div>\n        </section>\n")

page = open(PAGE, encoding="utf-8").read()
a = page.index(START) + len(START)
b = page.index(END, a)
page = page[:a] + "".join(out) + page[b:]
open(PAGE, "w", encoding="utf-8").write(page)

n = sum(len(p) for _, p in chapters)
print(f"Photo wall rebuilt: {n} photos, {len(chapters)} chapters.")
