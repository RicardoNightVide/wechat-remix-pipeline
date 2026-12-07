#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""书目元数据辅助检索：从 Crossref 检索可能匹配的文献记录。命中不证明论文支持正文论点，也不评价研究质量；未命中不代表研究不存在。必须回到原始来源核对。

用法:
    python verify_refs.py refs.txt            # 每行一条，如 "Roediger & Karpicke 2006 testing effect"
    python verify_refs.py --claims 稿件.md    # 自动抽取带 年/《》/et al. 的引用句

输出:
    命中 → 候选书目元数据（回到原始来源核对后才能引用）
    未命中 → NO CANDIDATE；不代表文献不存在，需改用其他来源核验
"""
from __future__ import annotations

import html
import json
import re
import sys
import urllib.parse
import urllib.request

API = "https://api.crossref.org/works"
MAILTO = "research-check@example.com"


def query(term: str, rows: int = 3) -> list[dict]:
    url = f"{API}?{urllib.parse.urlencode({'query.bibliographic': term, 'rows': rows, 'mailto': MAILTO})}"
    req = urllib.request.Request(url, headers={"User-Agent": f"ref-verifier/1.0 (mailto:{MAILTO})"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    out = []
    for it in data.get("message", {}).get("items", []):
        out.append({
            "title": (it.get("title") or [""])[0],
            "year": (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
            "journal": html.unescape((it.get("container-title") or [""])[0]),
            "authors": ", ".join(
                f"{a.get('family','')} {''.join(p[0] for p in a.get('given','').split() if p)}".strip()
                for a in it.get("author", [])[:4]),
            "doi": it.get("DOI", ""),
        })
    return out


def extract_claims(md: str) -> list[str]:
    pats = [
        r"[^。！？\n]{0,40}\d{4}\s*年[^。！？\n]{0,60}",       # 2019 年《…》…
        r"[^。！？\n]{0,40}《[^》]{3,40}》[^。！？\n]{0,40}",
        r"[A-Z][a-zA-Z\-]+ (?:et al\.?|&) [A-Z][a-zA-Z\-]+,? \d{4}[^。\n]{0,40}",
        r"[^。！？\n]{0,30}(?:研究|实验|调查)(?:显示|表明|发现)[^。！？\n]{0,60}",
    ]
    found: list[str] = []
    for p in pats:
        found += [m.group(0).strip() for m in re.finditer(p, md)]
    seen, uniq = set(), []
    for f in found:
        k = f[:24]
        if k not in seen:
            seen.add(k)
            uniq.append(f)
    return uniq


def relevance(term: str, hit: dict) -> float:
    """粗略相关性：查询词中有多少出现在命中标题/作者里。"""
    toks = [t.lower() for t in re.findall(r"[A-Za-z\u4e00-\u9fa5]{3,}", term)]
    if not toks:
        return 1.0
    hay = (hit.get("title", "") + " " + hit.get("authors", "") + " " + str(hit.get("journal", ""))).lower()
    hit_n = sum(1 for t in toks if t in hay)
    return hit_n / len(toks)


def main() -> None:
    args = sys.argv[1:]
    claims_mode = "--claims" in args
    if claims_mode:
        args.remove("--claims")
    if not args:
        sys.exit(__doc__)
    path = args[0]
    text = open(path, encoding="utf-8").read()
    terms = extract_claims(text) if claims_mode else [l.strip() for l in text.splitlines() if l.strip()]

    bad = 0
    for t in terms:
        hits = query(t)
        best = hits[0] if hits else None
        print(f"\n· 待核: {t[:70]}")
        if not best or not best["title"] or relevance(t, best) < 0.34:
            bad += 1
            print("  ⚠ NO CANDIDATE — Crossref 未返回候选；不代表研究不存在，请改用原始来源核验")
            if best and best["title"]:
                print(f"     （最相近的是「{best['title'][:50]}」，与说法不符）")
            continue
        print(f"  ⚠ 候选元数据（非论点核验结果）：{best['title'][:80]}")
        print(f"     {best['authors']} · {best['year']} · {best['journal'][:50]}")
        print(f"     https://doi.org/{best['doi']}")
    print(f"\n共 {len(terms)} 条，未找到候选 {bad} 条。此脚本不验证论点支持程度；请逐条核对 claim_matrix.csv 与原始证据。")


if __name__ == "__main__":
    main()