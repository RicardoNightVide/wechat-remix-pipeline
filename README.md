# wechat-remix-pipeline

豆包工作台内运行的微信公众号内容研究与生产 Skill：支持原文适配度判定、深度研究、独立写作、配图、排版、草稿管理与数据复盘。

目标不是洗稿，而是建立可核验的知识与证据，再写出有独立观点和解释力的文章。

## 目录结构

```
wechat-remix-pipeline/
├── SKILL.md
├── CHANGELOG-V2.md
├── references/
│   ├── account-profile.md
│   ├── account-profile-v2.md
│   ├── remix-fit-assessment.md
│   ├── article-discovery-quality-gate.md
│   ├── compliance-tones.md
│   ├── topic-backlog.md
│   ├── topic-discovery.md
│   ├── senior-policy-verification.md
│   ├── analytics-review.md
│   ├── research-workflow-v2.1.md
│   ├── deep-writing-system.md
│   ├── writing-review-checklist.md
│   ├── mainland-network-compatibility.md
│   ├── persona-positioning.md
│   ├── persona-voice-guide.md
│   ├── expert-experience-library.md
│   ├── persona-content-strategy.md
│   ├── consultation-conversion.md
│   ├── persona-review-checklist.md
│   └── wechat-image-style-routing.md
├── scripts/
    ├── fetch_article.py
    ├── verify_refs.py
    ├── md2wechat_html.py
    ├── img_prep.py
    ├── verify_html.py
    ├── draft_admin.py
    ├── analytics_report.py
    ├── rank_candidates.py
    ├── sample_candidates.json
    ├── init_research_run.py
    └── sample_metrics.csv
└── tests/
    └── test_rank_candidates.py
```

## 安装

将整个目录放到豆包/Agent 可识别的 Skill 路径之一：

- `~/.agents/skills/wechat-remix-pipeline/`
- 或 `~/Library/Application Support/Doubao/Default/.doubao/agent_mode/workspace/.skills/wechat-remix-pipeline/`

依赖的外部 Skill/工具需在实际工作台中安装并验证：`doubao-wechat-writing`、`doubao-creative-design`、`byted-mediakit-image`、`doubao-headlines-calendar`、`doubao-human-signal`、`doubao-multiplatform-rewrite`、网页搜索/浏览器、文件解析工具。工具是否可用取决于豆包版本、账号权限和本机环境。

## V2.0 能力

- 多账号：`youth_learning`、`senior_brain`、`senior_life`、`brain_science_general`。
- 主动选题、养老金/康养/适老化政策核验、数据复盘。
- 保留抓文、适配度闸门、事实核验、图片处理、HTML 排版、自检和公众号草稿管理。
- 正式发布必须用户明确确认。

## 公众号配图

微信公众号配图使用 `references/wechat-image-style-routing.md`：按文章内容选择摄影、编辑摄影、手绘插画、信息图或静物/场景图，允许同篇合理混搭，不强制统一模板。

本仓库只包含微信公众号生产流程，不包含小红书图片 Skill、朗姆风视觉规范或小红书参考图。小红书图片能力独立维护在 [xhs-langmu-skill](https://github.com/RicardoNightVide/xhs-langmu-skill)，两个 Skill 不互相依赖，也不得在公众号任务中自动加载小红书视觉规则。

## V2.1 深度研究与写作增强

- **豆包优先、大陆网络优先**：核心流程不依赖海外模型 API；国内政府/主管部门、国内期刊/大学/科研机构公开资源和用户合法提供的文献优先。海外数据库仅作可选补充，无法访问必须如实记录。
- **深度研究**：原文结构与主张解析、原子化 `claim_matrix.csv`、检索日志、研究质量评价、交叉核验、论点—证据映射和研究报告。
- **深度写作**：编辑立意卡、中心论点、概念澄清、机制解释、证据辨析、反方观点/适用边界和现实转译。
- **双账号写作口径**：青少年学习力与中老年脑健康/生活政策分别配置专业解释、读者需求和风险边界。
- **编辑审稿与修改闭环**：包含事实、逻辑、研究质量、语言、人设风险审查，版本化草稿和最终版复审。
- **研究数字核验**：区分综述总体样本与单项结局分析样本、亚组与总体效应、在线发表与正式卷期年份。
- **研究资料夹初始化**：`python scripts/init_research_run.py ./run_01 --account youth_learning`。

### 每篇研究型文章新增交付

`source_analysis.md`、`claim_matrix.csv`、`search_log.md`、`research_report.md`、`editorial_brief.md`、`review_report.md`、`issue_register.csv`、`final_acceptance.md`。

研究报告未完成不得进入正式写作；高风险医疗、药物、诊断和养老金/养老服务政策内容须完成人工或专家复核后才可进入草稿箱。初始化脚本只创建空白模板，不代表研究或核验已经完成。

## 大陆网络与能力边界

Skill 本身是流程规范和本地脚本，不会自动赋予豆包访问知网、万方、期刊全文或本地文件的权限。实际访问能力需要在用户当前豆包账号和网络环境中验证。不得绕过登录、付费墙或地域限制；无法获取全文时必须标注“仅摘要/元数据/未获取”，不得声称阅读全文。

## 安全要求

- 凭据只存本机安全配置目录，不进入仓库、稿件或日志。
- 不提交真实读者、学生或患者的可识别信息。
- 不自动正式发布；发布必须用户明确确认。
- 删除旧草稿前列出匹配项并取得用户确认。
- 不伪造来源、文献、研究过程、案例或政策状态。

## 迭代约定

每次升级在独立分支完成，自检后提交 PR；参考文件、脚本和 SKILL 路由必须保持一致。研究型稿件保留版本化草稿、issue_register.csv 和 final_acceptance.md；任何“已修复”都必须能在最终稿中定位。

## V2.1 专家型人设系统

- 青少年公众号：个人专家型表达，基于脑科学、教育研究和团队专业支持；不虚构个人履历、从业年限或服务案例。
- 中老年公众号：认知方舟机构专业型表达，基于养老政策研究、康养/适老化资料和团队专业支持；不虚构机构资历、专家背书或服务能力。
- 转化路径：文章建立信任后邀请读者自愿私信，再澄清需求、判断服务范围并介绍真实服务或合规转介。

## V2.2 文章发现与抓取质量闸门

- 在原有文章生产流水线前增加候选发现、来源分层、原文完整度检查、去重和质量评分。
- 重点评估专业性与证据质量（25 分）、读者吸引力（20 分）、传播潜力（20 分）、账号匹配度（15 分）、独特解释价值（10 分）和时效性（10 分）。
- 没有可核验传播数据时，传播潜力按代理信号/未知处理，不得编造阅读量或爆款结论。
- `scripts/rank_candidates.py` 只负责对已填写评分的候选排序，不会联网抓取或代替事实核验。
- 博查、百度搜索 API 与 Jina Reader 等均为可选适配；核心流程仍可使用豆包内置搜索，不强制新增 API 密钥。
- 本次不改动原有文章抓取脚本、深度研究、写作、配图、排版、双账号草稿箱和发布安全逻辑。

运行候选排序示例：

```bash
python scripts/rank_candidates.py scripts/sample_candidates.json /tmp/candidate_ranking.csv
python -m unittest discover -s tests -v
```
