#!/usr/bin/env python3
"""Rebuild the China trip gallery in index.html from china_trip/order.txt.

order.txt format (one item per line):
    # Chapter title        -> a chapter heading
    photo20_02.jpg         -> a photo (file in china_trip/full/)
Blank lines are ignored. Photos not listed are not shown.

Usage (from the repo root):  python3 china_trip/build_gallery.py
"""
import html
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, "index.html")
ORDER = os.path.join(HERE, "order.txt")

START = '<div class="gallery">\n'
END = "            </div>"

lines = []
title = ""
missing = []
for raw in open(ORDER, encoding="utf-8"):
    line = raw.strip()
    if not line:
        continue
    if line.startswith("#"):
        title = line.lstrip("#").strip()
        lines.append(f'                <h3 lang="zh-CN">{html.escape(title)}</h3>\n')
    else:
        if not os.path.exists(os.path.join(HERE, "full", line)):
            missing.append(line)
            continue
        alt = html.escape(title or "中国之旅照片", quote=True)
        lines.append(
            f'                <img src="china_trip/full/{html.escape(line, quote=True)}" alt="{alt}" loading="lazy">\n'
        )

if missing:
    print("Unknown photos (skipped):", ", ".join(missing), file=sys.stderr)

page = open(INDEX, encoding="utf-8").read()
a = page.index(START) + len(START)
b = page.index(END, a)
page = page[:a] + "".join(lines) + page[b:]
open(INDEX, "w", encoding="utf-8").write(page)

n = sum(1 for l in lines if "<img" in l)
print(f"Gallery rebuilt: {n} photos, {len(lines) - n} chapters.")
