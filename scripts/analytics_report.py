#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从平台 CSV 生成按账号/平台分组的数据复盘；仅依赖 Python 标准库。
用法：python scripts/analytics_report.py metrics.csv [report.md]
必需列：date,account,platform,topic,impressions,reads,likes,comments,shares,favorites,new_followers
可选列：leads,conversions。空值为未知，不视为 0。
"""
from __future__ import annotations
import csv
import sys
from collections import defaultdict
from pathlib import Path

REQUIRED = {"date", "account", "platform", "topic", "impressions", "reads", "likes", "comments", "shares", "favorites", "new_followers"}
OPTIONAL = {"leads", "conversions"}


def number(value: str | None) -> float | None:
    if value is None or value.strip() == "":
        return None
    try:
        n = float(value)
    except ValueError as exc:
        raise ValueError(f"invalid number: {value!r}") from exc
    if n < 0:
        raise ValueError(f"negative metric: {value!r}")
    return n


def ratio(a: float | None, b: float | None) -> str:
    return "N/A" if a is None or b is None or b == 0 else f"{a / b:.1%}"


def generate(csv_path: Path) -> str:
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        missing = REQUIRED - fields
        if missing:
            raise ValueError("missing required columns: " + ", ".join(sorted(missing)))
        groups = defaultdict(list)
        for line, row in enumerate(reader, 2):
            if not all(row.get(k, "").strip() for k in ("date", "account", "platform")):
                raise ValueError(f"line {line}: date/account/platform cannot be empty")
            metrics = {k: number(row.get(k)) for k in REQUIRED | OPTIONAL if k not in {"date", "account", "platform", "topic"} and k in fields}
            groups[(row["account"], row["platform"])].append({**row, **metrics})
    out = ["# 内容数据复盘", "", f"数据文件：`{csv_path.name}`", "", "> 按账号与平台分组；不同平台口径不直接横向排名，空值不当作 0。", ""]
    if not groups:
        return "\\n".join(out + ["本次没有可统计记录。", ""])
    for (account, platform), rows in sorted(groups.items()):
        def total(key):
            values = [r.get(key) for r in rows]
            # Unknown values must not silently undercount group totals.
            return None if not values or any(v is None for v in values) else sum(values)
        imp, reads = total("impressions"), total("reads")
        likes, comments, shares, favorites = (total(k) for k in ("likes", "comments", "shares", "favorites"))
        followers = total("new_followers")
        interactions = None if any(v is None for v in (likes, comments, shares, favorites)) else likes + comments + shares + favorites
        out.extend([f"## {account} / {platform}", "", f"- 内容数：{len(rows)}",
                    f"- 日期范围：{min(r['date'] for r in rows)} 至 {max(r['date'] for r in rows)}",
                    f"- 曝光：{imp if imp is not None else 'N/A'}", f"- 阅读/播放：{reads if reads is not None else 'N/A'}",
                    f"- 阅读/曝光率：{ratio(reads, imp)}", f"- 互动总量：{interactions if interactions is not None else 'N/A'}",
                    f"- 互动率：{ratio(interactions, reads)}", f"- 分享率：{ratio(shares, reads)}",
                    f"- 新增关注：{followers if followers is not None else 'N/A'}", f"- 关注转化率：{ratio(followers, reads)}"])
        leads, conversions = total("leads"), total("conversions")
        if "leads" in fields or "conversions" in fields:
            out.extend([f"- 线索：{leads if leads is not None else 'N/A'}", f"- 转化：{conversions if conversions is not None else 'N/A'}",
                        f"- 线索转化率：{ratio(conversions, leads)}"])
        topics = defaultdict(int)
        for row in rows:
            topics[row.get("topic") or "未分类"] += 1
        out.extend(["", "内容主题分布："] + [f"- {topic}：{count} 篇" for topic, count in sorted(topics.items(), key=lambda x: (-x[1], x[0]))] + [""])
    out.extend(["## 编辑复盘提示", "", "1. 核对周期、平台口径、缺失值与外部流量因素。",
                "2. 按账号自身历史基线比较，不跨平台排名。",
                "3. 样本不足只记录观察，不下确定结论。",
                "4. 将脱敏后的高频评论问题回流选题池。", ""])
    return "\n".join(out)


def main() -> None:
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    report = generate(Path(sys.argv[1]).expanduser())
    if len(sys.argv) == 3:
        Path(sys.argv[2]).expanduser().write_text(report, encoding="utf-8")
    else:
        print(report)

if __name__ == "__main__":
    main()
