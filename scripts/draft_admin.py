#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""草稿箱管理：列草稿、按 media_id 或标题关键词删旧草稿。

推送前如果上一版还留在草稿箱，先删掉再推新的，避免草稿堆积。
凭据复用 doubao-wechat-writing 的本地配置（~/.config/doubao-wechat-writing/wechat-mp.json），
不重复保存密钥。

用法:
    python draft_admin.py list
    python draft_admin.py delete --media-id <media_id> --yes
    python draft_admin.py delete --title "完整标题" --yes
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SKILL_SCRIPT = (Path.home() / "Library/Application Support/Doubao/Default/.doubao/agent_mode/"
                "workspace/.skills/doubao-wechat-writing/scripts/wechat_mp_api_publish.py")
sys.path.insert(0, str(SKILL_SCRIPT.parent))
import wechat_mp_api_publish as w  # noqa: E402


def _token() -> str:
    cfg = w.load_local_config(w.local_config_path(None))
    payload = {"appid": cfg.get("appid"), "appsecret": cfg.get("appsecret")}
    token, warnings = w.get_access_token(payload, Path.cwd())
    for wn in warnings:
        print(f"⚠ {wn}")
    return token


def list_drafts(token: str) -> list[dict]:
    data = w.http_json("POST", w.api_url("draft/batchget", token),
                       {"offset": 0, "count": 20, "no_content": 1})
    items = data.get("item", []) or []
    rows = []
    for it in items:
        news = (it.get("content") or {}).get("news_item") or []
        title = news[0].get("title", "") if news else ""
        rows.append({"media_id": it.get("media_id"), "title": title,
                     "update_time": it.get("update_time")})
    return rows


def delete(token: str, media_id: str) -> None:
    w.http_json("POST", w.api_url("draft/delete", token), {"media_id": media_id})
    print(f"已删除草稿 {media_id}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="action", required=True)
    sub.add_parser("list")
    dp = sub.add_parser("delete")
    dp.add_argument("--media-id")
    dp.add_argument("--title")
    dp.add_argument("--yes", action="store_true", help="确认执行删除；不传入时仅预览目标并退出")
    args = ap.parse_args()

    token = _token()
    if args.action == "list":
        rows = list_drafts(token)
        if not rows:
            print("草稿箱为空")
        for r in rows:
            print(f"{r['media_id']}  {r['title']}")
        return

    target_id = args.media_id
    if not target_id and args.title:
        matches = [r for r in list_drafts(token) if args.title == (r["title"] or "")]
        if len(matches) != 1:
            if not matches:
                sys.exit(f"未找到标题完全匹配「{args.title}」的草稿")
            sys.exit(f"存在 {len(matches)} 个同名草稿；请先使用 list 确认 media_id，再显式指定 --media-id")
        target_id = matches[0]["media_id"]
    if not target_id:
        sys.exit("delete 需要 --media-id 或 --title")
    if not args.yes:
        print(f"待删除草稿 media_id：{target_id}")
        print("当前为预览模式，未执行删除。确认目标无误后重新运行并添加 --yes。")
        return
    delete(token, target_id)


if __name__ == "__main__":
    main()