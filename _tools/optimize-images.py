#!/usr/bin/env python3
"""Стискає фото сайту у WebP.

Для кожного фото з images/, яке є на сторінках, робить:
  <назва>.webp        — повний розмір (до 1920 px), якщо оригінал не WebP;
  <назва>-w<N>.webp   — зменшені копії для місць, де фото показується дрібно.

Оригінали лишаються на місці (на них можуть вести старі посилання).
Генератор (_src/build.py) сам підставляє найменший файл, якого досить.

Запуск: python3 _tools/optimize-images.py
"""
import os
import re
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "images")
PAGES = os.path.join(ROOT, "_src", "pages")
sys.path.insert(0, os.path.join(ROOT, "_src"))
from build import IMG_MAX, POSTS, bucket_for  # noqa: E402

QUALITY = 80


def used_images():
    """{wix_id: {ширини}} з усіх сторінок; картки статей — 900 px."""
    used = {}
    for dirpath, _, files in os.walk(PAGES):
        for name in files:
            if not name.endswith(".html"):
                continue
            text = open(os.path.join(dirpath, name), encoding="utf-8").read()
            for m in re.finditer(r"\{\{img:([^}|]+)(?:\|(\d+))?\}\}", text):
                used.setdefault(m.group(1).strip(), set()).add(int(m.group(2) or IMG_MAX))
    for _slug, _title, img in POSTS:
        used.setdefault(img, set()).add(900)
    return used


def save_webp(im, path, width=None):
    im = im.copy()
    limit = width or IMG_MAX
    if max(im.size) > limit:
        im.thumbnail((limit, limit), Image.LANCZOS)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
    im.save(path, "WEBP", quality=QUALITY, method=6)


def main():
    made = 0
    before = after = 0
    for wix_id, widths in sorted(used_images().items()):
        src = os.path.join(IMAGES, wix_id.replace("~", "-"))
        if not os.path.exists(src):
            print("немає файлу:", src)
            continue
        stem = src.rsplit(".", 1)[0]
        im = Image.open(src)
        before += os.path.getsize(src)
        full = stem + ".webp"
        if not src.lower().endswith(".webp") and not os.path.exists(full):
            save_webp(im, full)
            made += 1
        best = full if os.path.exists(full) else src
        for w in sorted(widths):
            b = bucket_for(w)
            if b is None or max(im.size) <= b:
                continue
            out = f"{stem}-w{b}.webp"
            if not os.path.exists(out):
                save_webp(im, out, b)
                made += 1
        after += os.path.getsize(best)
    print(f"нових файлів: {made}; повнорозмірні фото: {before/1e6:.1f} МБ → {after/1e6:.1f} МБ")


if __name__ == "__main__":
    main()
