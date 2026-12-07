#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""初始化一篇研究型公众号文章的资料夹与空白模板（仅标准库）。

用法：python scripts/init_research_run.py <目录> [--account youth_learning|senior_brain|senior_life|brain_science_general]
不会联网、不会调用模型，也不会自动填充研究结论。
"""
from __future__ import annotations
import argparse
import csv
from pathlib import Path

ACCOUNTS = ("youth_learning", "senior_brain", "senior_life", "brain_science_general")
FILES = {
    "source_analysis.md": "# 原始材料深度解析\n\n## 材料身份\n\n## 结构地图\n\n## 核心主张\n\n## 数据与研究细节\n\n## 专业术语\n\n## 证据链\n\n## 缺口与疑点\n\n## 读者价值\n",
    "search_log.md": "# 检索日志\n\n| 日期 | 数据库/网站 | 完整检索式 | 筛选结果 | 原文链接 | 备注/访问状态 |\n|---|---|---|---|---|---|\n",
    "research_report.md": "# 独立研究报告\n\n## 研究问题与账号\n\n## 检索范围、日期与检索式\n\n## 核心结论\n\n## 论点—证据映射\n\n## 研究质量评价\n\n## 官方政策/数据核验\n\n## 争议与证据缺口\n\n## 可写/不可写内容\n\n## 专家复核问题\n\n## 参考文献\n",
    "editorial_brief.md": "# 编辑立意卡\n\n- 账号：\n- 目标读者：\n- 表层问题：\n- 深层问题：\n- 中心论点：\n- 文章增量：\n- 关键证据：\n- 叙事张力：\n- 读者行动：\n- 不写内容：\n",
    "outline.md": "# 文章大纲\n\n## 核心论点\n\n## 开篇任务\n\n## 章节与论证功能\n\n## 反方观点/适用边界\n\n## 结尾任务\n",
    "draft.md": "# 正文草稿\n\n",
    "references.md": "# 参考文献与来源\n\n每条引用应对应正文具体论点/claim_id，并提供原始链接、访问日期和核验状态。\n",
    "review_report.md": "# 编辑审稿报告\n\n请按 references/writing-review-checklist.md 逐项检查。\n",
}
def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--account", choices=ACCOUNTS, default="brain_science_general")
    args = parser.parse_args()
    root = args.directory.expanduser()
    if root.exists() and any(root.iterdir()):
        raise SystemExit(f"拒绝覆盖非空目录：{root}")
    root.mkdir(parents=True, exist_ok=True)
    for name, content in FILES.items():
        (root / name).write_text(content, encoding="utf-8")
    with (root / "claim_matrix.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["claim_id","claim_text","claim_type","account_id","source_origin","source_url","search_query","evidence_source","evidence_url","source_date","study_design","population","sample_size","follow_up","outcome","effect_size","uncertainty","limitations","conflict_status","evidence_grade","review_status","article_location"])
    (root / "run.yaml").write_text(f"account_id: {args.account}\ncreated_from_template: true\nresearch_status: not_started\n", encoding="utf-8")
    print(f"已初始化研究资料夹：{root}")
    print("注意：模板为空不代表研究已完成；请按 V2.1 研究流程填写并核验。")
if __name__ == "__main__":
    main()
