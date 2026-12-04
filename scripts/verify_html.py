#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""推送前自检：HTML 里有没有 base64 残留、本地图片路径是否存在、章节是否齐全。

用法:
    python verify_html.py <preview.html> [期望章节数]

退出码 0 = 无阻断问题；1 = 有必须修的问题。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    html_path = Path(sys.argv[1]).expanduser()
    expect_sec = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    html = html_path.read_text(encoding="utf-8")
    base = html_path.parent
    errors, warnings = [], []

    if "data:image/" in html and "base64" in html:
        errors.append("正文仍含 base64 图片残留，必须先换成本地路径由发布脚本传 CDN")

    imgs = re.findall(r'<img[^>]+src="([^"]+)"', html)
    for src in imgs:
        if src.startswith(("http://", "https://")):
            continue
        if not (base / src).is_file():
            errors.append(f"图片文件不存在：{src}")

    secs = len(re.findall(r"<h2", html))
    if expect_sec and secs != expect_sec:
        warnings.append(f"章节数 {secs}，与预期 {expect_sec} 不符，请核对")

    if not imgs:
        warnings.append("正文没有任何图片，确认是否漏配")

    for e in errors:
        print(f"❌ {e}")
    for w in warnings:
        print(f"⚠ {w}")
    print(f"\n图片 {len(imgs)} 张，章节 {secs} 个。")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()