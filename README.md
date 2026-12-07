# wechat-remix-pipeline

豆包工作台内运行的公众号推文仿写流水线 Skill：把一篇外部爆文走完「适配度判定 → 抓文 → 核验 → 独立成稿 → 重画配图 → 内联排版 → 建草稿箱」。

目标不是洗稿，而是学到原文骨架再写一篇自己的：结构可以像，事实必须真，配图必须重画。

## 目录结构

```
wechat-remix-pipeline/
├── SKILL.md
├── CHANGELOG-V2.md
├── references/
│   ├── account-profile.md             # V1 青少年档案（保留兼容）
│   ├── account-profile-v2.md          # V2 多账号档案
│   ├── remix-fit-assessment.md        # 原文适配度闸门
│   ├── compliance-tones.md            # 写作合规
│   ├── style-langmu.md                # 配图风格
│   ├── topic-backlog.md               # 选题沉淀
│   ├── topic-discovery.md             # 主动选题发现
│   ├── senior-policy-verification.md  # 养老金/康养/适老化核验
│   └── analytics-review.md            # 数据复盘口径
│   ├── research-workflow-v2.1.md       # 深度研究与证据核验\n│   ├── deep-writing-system.md          # 深度文章写作方法\n│   ├── writing-review-checklist.md     # 编辑审稿清单\n│   └── mainland-network-compatibility.md # 大陆网络兼容策略\n└── scripts/
    ├── fetch_article.py
    ├── verify_refs.py
    ├── md2wechat_html.py
    ├── img_prep.py
    ├── verify_html.py
    ├── draft_admin.py
    ├── analytics_report.py
    ├── init_research_run.py            # 初始化研究资料夹\n    └── sample_metrics.csv
```

## 安装

把整个目录放到本机 Skill 搜索路径之一：

- `~/.agents/skills/wechat-remix-pipeline/`
- 或 `~/Library/Application Support/Doubao/Default/.doubao/agent_mode/workspace/.skills/wechat-remix-pipeline/`

依赖外部 Skill（不在本仓库内，由工作台提供）：`doubao-wechat-writing`（写作口径与官方推送脚本）、`doubao-creative-design`（配图生成）、`byted-mediakit-image`（图片瘦身/抠图）、`doubao-headlines-calendar`、`doubao-human-signal`、`doubao-multiplatform-rewrite`、博查搜索、`xparse-parse` / `camscanner-mcp`。

## 运行环境要点

- Python 脚本用独立 venv 解释器运行；系统 Python 版本过新时部分依赖可能装不上。
- 公众号凭据（AppID/AppSecret）只存本机 `~/.config/doubao-wechat-writing/wechat-mp.json`（0600），**不进仓库、不进稿件、不进脚本**。
- 推送只走 `doubao-wechat-writing` 自带的官方接口脚本，不自写接口；正式发表必须用户二次确认。

## 已知耦合点（迭代时优先处理）

- `scripts/draft_admin.py` 通过内置 `doubao-wechat-writing` 的发布脚本路径复用 token；跨机或内置 Skill 路径变动时，需改为环境变量覆盖或参数传入。

## 迭代约定

- 每次按指令改完：在独立分支改稿 → 自检脚本/文档一致 → commit → PR；经审查后再合并。
- 参考文件与脚本的口径变更，同步更新 `SKILL.md` 路由与本 README 目录结构。
- 不在仓库内提交任何凭据、token、真实读者/学生个案信息。


## V2.0 新增能力

- 多账号：`youth_learning`、`senior_brain`、`senior_life`、`brain_science_general`。
- 主动选题：见 `references/topic-discovery.md`，无需每次提供原文链接。
- 养老金/康养/适老化核验：见 `references/senior-policy-verification.md`。
- 数据复盘：见 `references/analytics-review.md`；使用 `python scripts/analytics_report.py metrics.csv report.md`。
- 账号口径：见 `references/account-profile-v2.md`。原 `account-profile.md` 保留不覆盖。
- 变更记录：`CHANGELOG-V2.md`。

原有抓文、文献核验、配图、排版、HTML 自检、草稿箱管理功能保留。正式发布必须用户明确确认。
