#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把仿写稿 markdown 渲染成微信公众号可用的「内联样式」HTML。

为什么要自己做 HTML：公众号编辑器会剥离 <style>/class，只有行内 style 能生效；
内置发布脚本自带的 clean/minimal 两档太素，这里提供三种可复用的杂志感版式。

用法:
    python md2wechat_html.py <article.md> <out.html> [theme]
      theme ∈ zen | study_blue | minimal   (默认 zen)
      article.md 中 `::img 1` 会被替换成 images/img01.* 图片块

支持的 markdown 子集：
    # / ## / ###      标题（## 自动编章节号）
    > 文字            金句卡
    - 文字            要点列表
    | a | b |         表格（第二行为分隔行）
    **粗体** *斜体*
    ---               分隔线
    ::img N           插图（可与下一行 `图注：xxx` 配图注）
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

THEMES = {
    "zen": {
        "wrap": "font-size:16px;line-height:1.9;color:#2b2b2b;letter-spacing:.02em;background:#fff;",
        "h2": "margin:44px 0 20px;font-size:19px;font-weight:700;color:#1a1a1a;line-height:1.5;",
        "h3": "margin:30px 0 14px;font-size:17px;font-weight:700;color:#1a1a1a;",
        "p": "margin:0 0 20px;font-size:16px;line-height:1.95;color:#2b2b2b;text-align:justify;",
        "quote": ("margin:0 0 24px;padding:18px 20px;background:#faf8f3;border:none;"
                  "border-radius:2px;color:#4a4237;font-size:15.5px;line-height:1.9;"),
        "li": "margin:0 0 10px;font-size:16px;line-height:1.9;color:#2b2b2b;",
        "hr": "border:0;border-top:1px solid #e8e2d6;margin:34px 0;",
        "cap": "margin:8px 0 26px;font-size:13px;color:#9a9a9a;text-align:center;letter-spacing:.05em;",
        "num": "display:inline-block;margin-right:8px;color:#c0a062;font-family:Georgia,serif;",
        "th": "padding:10px 12px;background:#f3efe6;color:#3a3226;font-size:14px;text-align:left;",
        "td": "padding:10px 12px;border-bottom:1px solid #eee8dc;font-size:14px;color:#2b2b2b;",
    },
    "study_blue": {
        "wrap": "font-size:16px;line-height:1.9;color:#1f2a37;letter-spacing:.02em;background:#fff;",
        "h2": ("margin:40px 0 18px;padding-left:12px;border-left:4px solid #1e5aa8;font-size:19px;"
               "font-weight:700;color:#12305c;line-height:1.5;"),
        "h3": "margin:28px 0 12px;font-size:17px;font-weight:700;color:#1e5aa8;",
        "p": "margin:0 0 18px;font-size:16px;line-height:1.9;color:#1f2a37;text-align:justify;",
        "quote": ("margin:0 0 22px;padding:16px 18px;background:#eef4fc;border-radius:6px;"
                  "color:#12305c;font-size:15.5px;line-height:1.85;"),
        "li": "margin:0 0 10px;font-size:16px;line-height:1.9;color:#1f2a37;",
        "hr": "border:0;border-top:1px solid #dbe6f5;margin:30px 0;",
        "cap": "margin:8px 0 24px;font-size:13px;color:#8798ae;text-align:center;",
        "num": "display:inline-block;margin-right:8px;color:#1e5aa8;font-weight:700;",
        "th": "padding:10px 12px;background:#eef4fc;color:#12305c;font-size:14px;text-align:left;",
        "td": "padding:10px 12px;border-bottom:1px solid #e6eef9;font-size:14px;color:#1f2a37;",
    },
    "minimal": {
        "wrap": "font-size:16px;line-height:1.85;color:#111;letter-spacing:.01em;background:#fff;",
        "h2": "margin:36px 0 16px;font-size:18px;font-weight:700;color:#111;",
        "h3": "margin:26px 0 12px;font-size:16.5px;font-weight:700;color:#111;",
        "p": "margin:0 0 18px;font-size:16px;line-height:1.85;color:#111;text-align:justify;",
        "quote": ("margin:0 0 22px;padding:12px 16px;border-left:3px solid #111;"
                  "color:#333;font-size:15.5px;line-height:1.85;"),
        "li": "margin:0 0 8px;font-size:16px;line-height:1.85;color:#111;",
        "hr": "border:0;border-top:1px solid #e2e2e2;margin:28px 0;",
        "cap": "margin:8px 0 22px;font-size:13px;color:#999;text-align:center;",
        "num": "display:inline-block;margin-right:8px;color:#111;",
        "th": "padding:9px 12px;background:#f5f5f5;color:#111;font-size:14px;text-align:left;",
        "td": "padding:9px 12px;border-bottom:1px solid #eee;font-size:14px;color:#111;",
    },
}


def inline(text: str) -> str:
    t = html.escape(text.strip())
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", t)
    return t


def find_image(base: Path, no: int) -> Path | None:
    for ext in ("png", "jpg", "jpeg", "gif", "webp"):
        p = base / "images" / f"img{no:02d}.{ext}"
        if p.is_file():
            return p
    return None


def render(md: str, base: Path, theme: str = "zen") -> str:
    s = THEMES.get(theme, THEMES["zen"])
    lines = md.splitlines()
    out: list[str] = [f'<section style="{s["wrap"]}">']
    sec = 0
    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        i += 1
        if not ln.strip():
            continue

        m = re.match(r"::img\s+(\d+)", ln.strip())
        if m:
            no = int(m.group(1))
            cap = ""
            if i < len(lines) and lines[i].strip().startswith("图注："):
                cap = lines[i].strip()[3:].strip()
                i += 1
            img = find_image(base, no)
            if img:
                cap_html = f'<figcaption style="{s["cap"]}">{inline(cap)}</figcaption>' if cap else ""
                out.append(f'<figure style="margin:26px 0 6px;padding:0;">'
                           f'<img src="{img.as_posix()}" style="width:100%;display:block;border-radius:4px;" />'
                           f'{cap_html}</figure>')
            else:
                out.append(f'<p style="{s["p"]}">［缺图 img{no:02d}］</p>')
            continue

        if ln.startswith("# "):
            continue  # 标题由平台字段承载
        if ln.startswith("### "):
            out.append(f'<h3 style="{s["h3"]}">{inline(ln[4:])}</h3>')
            continue
        if ln.startswith("## "):
            sec += 1
            num = f'<span style="{s["num"]}">{sec:02d}</span>'
            out.append(f'<h2 style="{s["h2"]}">{num}{inline(ln[3:])}</h2>')
            continue
        if ln.startswith("> "):
            buf = [ln[2:]]
            while i < len(lines) and lines[i].startswith("> "):
                buf.append(lines[i][2:])
                i += 1
            body = "<br/>".join(inline(x) for x in buf)
            out.append(f'<blockquote style="{s["quote"]}">{body}</blockquote>')
            continue
        if ln.strip() == "---":
            out.append(f'<hr style="{s["hr"]}" />')
            continue
        if ln.startswith("- "):
            items = [ln[2:]]
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:])
                i += 1
            lis = "".join(f'<li style="{s["li"]}">{inline(x)}</li>' for x in items)
            out.append(f'<ul style="margin:0 0 20px;padding-left:1.2em;">{lis}</ul>')
            continue
        if ln.startswith("|"):
            rows = [ln]
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            trs: list[str] = []
            for ri, row in enumerate(rows):
                if re.match(r"^\|[\s\-:|]+\|?$", row.strip()):
                    continue
                cells = [c.strip() for c in row.strip().strip("|").split("|")]
                tag = "th" if ri == 0 else "td"
                tds = "".join(f'<{tag} style="{s[tag]}">{inline(c)}</{tag}>' for c in cells)
                trs.append(f"<tr>{tds}</tr>")
            out.append('<table style="width:100%;border-collapse:collapse;margin:0 0 22px;'
                       'font-size:14px;">' + "".join(trs) + "</table>")
            continue
        out.append(f'<p style="{s["p"]}">{inline(ln)}</p>')

    out.append("</section>")
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("usage: md2wechat_html.py <article.md> <out.html> [zen|study_blue|minimal]")
    src = Path(sys.argv[1]).expanduser()
    theme = sys.argv[3] if len(sys.argv) > 3 else "zen"
    frag = render(src.read_text(encoding="utf-8"), src.parent, theme)
    Path(sys.argv[2]).expanduser().write_text(frag, encoding="utf-8")
    print(f"已生成 {sys.argv[2]}（theme={theme}，{len(frag)} 字符）")