#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公众号配图后处理：统一宽度、压缩到 2MB 内、封面裁 2.35:1。

用法:
    python img_prep.py batch <images目录>              # 批量处理正文图（原地替换为优化版）
    python img_prep.py cover <原图> <输出.jpg>        # 裁封面 2.35:1，1080 宽

正文图上限：宽 ≤1080，单张 <2MB，JPEG；透明图保留 PNG。
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

MAX_W = 1080
MAX_BYTES = 2 * 1024 * 1024
COVER_RATIO = 2.35
COVER_W = 1080


def _optimize(img: Image.Image, dst: Path) -> None:
    if img.width > MAX_W:
        img = img.resize((MAX_W, round(img.height * MAX_W / img.width)), Image.LANCZOS)
    if img.mode in ("RGBA", "P"):
        img.save(dst, "PNG", optimize=True)
        return
    img = img.convert("RGB")
    quality = 85
    while True:
        img.save(dst, "JPEG", quality=quality, optimize=True)
        if dst.stat().st_size <= MAX_BYTES or quality <= 60:
            break
        quality -= 8


def batch(d: Path) -> None:
    for f in sorted(d.iterdir()):
        if f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            continue
        img = Image.open(f)
        out = f.with_suffix(".jpg") if f.suffix.lower() != ".png" else f
        _optimize(img, out)
        print(f"{f.name}: {img.width}x{img.height} -> {out.name} {out.stat().st_size//1024}KB")


def cover(src: Path, dst: Path) -> None:
    img = Image.open(src).convert("RGB")
    target_h = round(COVER_W / COVER_RATIO)
    scale = max(COVER_W / img.width, target_h / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left = (img.width - COVER_W) // 2
    top = (img.height - target_h) // 2
    img = img.crop((left, top, left + COVER_W, top + target_h))
    img.save(dst, "JPEG", quality=88, optimize=True)
    print(f"封面 {dst} {img.width}x{img.height} {dst.stat().st_size//1024}KB")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    if sys.argv[1] == "batch":
        batch(Path(sys.argv[2]).expanduser())
    elif sys.argv[1] == "cover":
        cover(Path(sys.argv[2]).expanduser(), Path(sys.argv[3]).expanduser())
    else:
        sys.exit("action ∈ batch | cover")