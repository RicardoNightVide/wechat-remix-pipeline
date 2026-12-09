#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rank article candidates using explicit, auditable editorial scores.

Usage:
  python scripts/rank_candidates.py candidates.json [ranking.csv]

Input is a JSON array. Each item must include:
  title, url, account_id, source_tier (S1/S2/S3),
  scores (expertise, attraction, spread, account_fit, originality, freshness; each 1-5),
  rationales (same six keys; non-empty),
  spread_signal (measured/proxy/unknown),
  spread_evidence (describe metric/source/window, proxy signals, or why unknown),
  hard_blockers (array; empty when none).

This script does not crawl websites, call APIs, infer popularity, or verify facts.
It only ranks assessments that an editor/model has already made and documented.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

WEIGHTS = {
    "expertise": 25,
    "attraction": 20,
    "spread": 20,
    "account_fit": 15,
    "originality": 10,
    "freshness": 10,
}
SIGNALS = {"measured", "proxy", "unknown"}
TIERS = {"S1", "S2", "S3"}


def normalize_url(url: str) -> str:
    parts = urlsplit(url.strip())
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise ValueError(f"invalid http(s) URL: {url}")
    host = parts.netloc.lower()
    path = parts.path.rstrip("/") or "/"
    # Keep content-identifying query parameters; remove common tracking parameters.
    tracking = {"from", "isappinstalled", "scene", "clicktime", "enterid", "utm_source",
                "utm_medium", "utm_campaign", "utm_content", "utm_term"}
    query_items = []
    for item in parts.query.split("&") if parts.query else []:
        key = item.split("=", 1)[0].lower()
        if key not in tracking:
            query_items.append(item)
    query = "&".join(query_items)
    return urlunsplit((parts.scheme.lower(), host, path, query, ""))


def validate(item: dict, index: int) -> list[str]:
    errors = []
    for key in ("title", "url", "account_id", "source_tier", "scores", "rationales",
                "spread_signal", "spread_evidence", "hard_blockers"):
        if key not in item:
            errors.append(f"candidate[{index}] missing {key}")
    if errors:
        return errors
    if not isinstance(item["source_tier"], str) or item["source_tier"] not in TIERS:
        errors.append(f"candidate[{index}] source_tier must be S1/S2/S3")
    if not isinstance(item["scores"], dict):
        errors.append(f"candidate[{index}] scores must be an object")
        return errors
    if not isinstance(item["rationales"], dict):
        errors.append(f"candidate[{index}] rationales must be an object")
        return errors
    for key in ("title", "account_id"):
        if not isinstance(item[key], str) or not item[key].strip():
            errors.append(f"candidate[{index}] {key} must be a non-empty string")
    if not isinstance(item["spread_signal"], str) or item["spread_signal"] not in SIGNALS:
        errors.append(f"candidate[{index}] spread_signal must be measured/proxy/unknown")
    if not isinstance(item["hard_blockers"], list):
        errors.append(f"candidate[{index}] hard_blockers must be an array")
    for key in WEIGHTS:
        value = item["scores"].get(key)
        if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 5:
            errors.append(f"candidate[{index}] scores.{key} must be integer 1..5")
        rationale = item["rationales"].get(key)
        if not isinstance(rationale, str) or not rationale.strip():
            errors.append(f"candidate[{index}] rationales.{key} must be non-empty")
    if item["spread_signal"] == "unknown" and isinstance(item["scores"].get("spread"), int):
        if item["scores"]["spread"] > 3:
            errors.append(f"candidate[{index}] unknown spread signal caps scores.spread at 3")
    if not isinstance(item["spread_evidence"], str) or not item["spread_evidence"].strip():
        errors.append(f"candidate[{index}] spread_evidence must explain signal status")
    try:
        normalize_url(item["url"])
    except Exception as exc:  # noqa: BLE001
        errors.append(f"candidate[{index}] {exc}")
    return errors


def weighted_score(scores: dict) -> int:
    return round(sum(scores[k] * weight / 5 for k, weight in WEIGHTS.items()))


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__.strip())
        return 2
    source = Path(sys.argv[1]).expanduser()
    target = Path(sys.argv[2]).expanduser() if len(sys.argv) == 3 else source.with_name("candidate_ranking.csv")
    try:
        candidates = json.loads(source.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: cannot read JSON: {exc}", file=sys.stderr)
        return 2
    if not isinstance(candidates, list):
        print("ERROR: input must be a JSON array", file=sys.stderr)
        return 2

    errors = []
    for i, item in enumerate(candidates):
        if not isinstance(item, dict):
            errors.append(f"candidate[{i}] must be an object")
        else:
            errors.extend(validate(item, i))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 2

    seen_urls: set[str] = set()
    seen_titles: set[tuple[str, str]] = set()
    rows = []
    for item in candidates:
        normalized = normalize_url(item["url"])
        title_key = (item["account_id"], " ".join(item["title"].split()).casefold())
        duplicate = normalized in seen_urls or title_key in seen_titles
        seen_urls.add(normalized)
        seen_titles.add(title_key)
        score = weighted_score(item["scores"])
        blockers = item["hard_blockers"]
        if duplicate:
            status, reason = "REJECT", "duplicate URL/title"
        elif blockers:
            status, reason = "REJECT", "; ".join(str(x) for x in blockers)
        elif item["source_tier"] == "S3":
            # S3 can surface reader questions, but cannot independently substantiate core facts.
            status, reason = "HOLD", "S3 is a discovery lead only; find S1/S2 sources before editorial selection"
        elif score >= 80:
            status, reason = "PRIORITY", "eligible for full-text review and primary-source verification"
        elif score >= 65:
            status, reason = "REVIEW", "needs source/angle improvement before selection"
        else:
            status, reason = "REJECT", "below editorial threshold"
        confidence = "LOW" if item["spread_signal"] == "unknown" else (
            "MEDIUM" if item["spread_signal"] == "proxy" else "DATA-AVAILABLE"
        )
        rows.append({
            "score": score, "status": status, "confidence": confidence,
            "account_id": item["account_id"], "title": item["title"], "url": item["url"],
            "source_tier": item["source_tier"], "spread_signal": item["spread_signal"],
            "spread_evidence": item["spread_evidence"], "reason": reason,
            **{f"score_{k}": item["scores"][k] for k in WEIGHTS},
        })

    rows.sort(key=lambda r: ({"PRIORITY": 0, "REVIEW": 1, "HOLD": 2, "REJECT": 3}[r["status"]], -r["score"]))
    fields = list(rows[0].keys()) if rows else [
        "score", "status", "confidence", "account_id", "title", "url", "source_tier",
        "spread_signal", "spread_evidence", "reason",
    ]
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"候选 {len(rows)} 条；优先 {sum(r['status']=='PRIORITY' for r in rows)} 条；"
          f"待复核 {sum(r['status'] in ('REVIEW','HOLD') for r in rows)} 条；"
          f"淘汰 {sum(r['status']=='REJECT' for r in rows)} 条")
    print(f"输出：{target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
