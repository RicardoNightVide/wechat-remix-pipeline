#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抓取微信公众号文章：正文 + 全部配图 + 图片位置。

用法:
    python fetch_article.py <url> <outdir>

产物:
    <outdir>/article.md          正文（图片以 ::img 编号占位符内联，便于后续定位插图）
    <outdir>/article.json        标题/作者/时间/图片清单/段落统计
    <outdir>/images/img01.png…   原图（已解码 &amp;）
"""
from __future__ import annotations

import json
import re
import sys
import urllib.parse
from pathlib import Path

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")


def fetch(url: str, outdir: Path) -> dict:
    outdir.mkdir(parents=True, exist_ok=True)
    imgdir = outdir / "images"
    imgdir.mkdir(exist_ok=True)

    r = requests.get(url, headers={"User-Agent": UA}, timeout=30)
    r.raise_for_status()
    try:
        html_text = r.content.decode("utf-8")
    except UnicodeDecodeError:
        html_text = r.content.decode(r.apparent_encoding or "gb18030", errors="replace")
    soup = BeautifulSoup(html_text, "lxml")

    title = (soup.select_one("#activity-name") or soup.select_one("h1.rich_media_title")
             or soup.find("meta", property="og:title"))
    if isinstance(title, Tag) and title.name == "meta":
        title = title.get("content", "")
    else:
        title = title.get_text(strip=True) if title else "未命名"
    title = re.sub(r"<[^>]+>", "", str(title)).strip()

    author_el = soup.select_one("#js_name") or soup.find("meta", property="og:article:author")
    author = (author_el.get("content") if isinstance(author_el, Tag) and author_el.name == "meta"
              else (author_el.get_text(strip=True) if author_el else ""))

    body = soup.select_one("#js_content") or soup.select_one(".rich_media_content")

    blocks: list[str] = []
    images: list[dict] = []

    def grab_image(tag: Tag) -> None:
        src = tag.get("data-src") or tag.get("src") or ""
        if not src or src.startswith("data:"):
            return
        src = src.replace("&amp;", "&")
        if "mmbiz.qpic" not in src:
            return
        no = len(images) + 1
        ext = "png" if "png" in src else ("gif" if "gif" in src else "jpg")
        name = f"img{no:02d}.{ext}"
        try:
            ir = requests.get(src, headers={"User-Agent": UA, "Referer": "https://mp.weixin.qq.com/"}, timeout=60)
            ir.raise_for_status()
            (imgdir / name).write_bytes(ir.content)
            ok = True
        except Exception as e:  # noqa: BLE001
            ok = False
            name = f"FAILED_{no}.{ext}:{e}"
        images.append({"no": no, "file": f"images/{name}" if ok else None, "src": src,
                       "alt": (tag.get("alt") or "").strip(), "ok": ok})
        blocks.append(f"::img {no}")

    def walk(node, depth: int = 0) -> None:
        if isinstance(node, NavigableString):
            txt = str(node).replace("\u200b", "").strip()
            if txt:
                blocks.append(txt)
            return
        if not isinstance(node, Tag):
            return
        if node.name in ("script", "style", "svg"):
            return
        if node.name == "img":
            grab_image(node)
            return
        if node.name in ("h1", "h2", "h3", "h4"):
            txt = node.get_text(" ", strip=True)
            if txt:
                blocks.append("#" * {"h1": 2, "h2": 2, "h3": 3, "h4": 4}[node.name] + " " + txt)
            return
        if node.name == "blockquote":
            txt = node.get_text("\n", strip=True)
            if txt:
                blocks.append("\n".join("> " + ln for ln in txt.splitlines() if ln.strip()))
            return
        if node.name == "li":
            txt = node.get_text(" ", strip=True)
            if txt:
                blocks.append("- " + txt)
            return
        if node.name == "table":
            rows = []
            for tr in node.find_all("tr"):
                cells = [td.get_text(" ", strip=True) for td in tr.find_all(["td", "th"])]
                if cells:
                    rows.append("| " + " | ".join(cells) + " |")
            if rows:
                if len(rows) > 1:
                    head = rows[0]
                    cols = head.count("|") - 1
                    rows.insert(1, "|" + "---|" * cols)
                blocks.append("\n".join(rows))
            return
        for child in node.children:
            walk(child, depth + 1)

    if body:
        walk(body)

    # 清理：合并碎片文本、去掉重复空行
    merged: list[str] = []
    for b in blocks:
        b = re.sub(r"[ \t]+", " ", b).strip()
        if not b:
            continue
        if merged and not b.startswith(("::img", "#", ">", "-", "|")) \
                and not merged[-1].startswith(("::img", "#", ">", "-", "|")) \
                and not b.endswith(("。", "！", "？", "：", "”", ")", "；", "…")) \
                and len(b) < 40:
            merged[-1] = merged[-1] + b
        else:
            merged.append(b)

    md = f"# {title}\n\n" + "\n\n".join(merged) + "\n"
    (outdir / "article.md").write_text(md, encoding="utf-8")

    meta = {"url": url, "title": title, "author": author,
            "image_count": len(images), "images": images,
            "char_count": len(re.sub(r"::img \d+", "", md))}
    (outdir / "article.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("usage: fetch_article.py <url> <outdir>")
    info = fetch(sys.argv[1], Path(sys.argv[2]).expanduser())
    print(f"标题: {info['title']}")
    print(f"作者: {info['author']}")
    print(f"正文约 {info['char_count']} 字，图片 {info['image_count']} 张")
    print(f"输出: {Path(sys.argv[2]).expanduser()}/article.md")