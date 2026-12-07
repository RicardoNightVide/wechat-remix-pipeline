---
name: wechat-remix-pipeline
description: >-
  把别人的公众号爆文「适配度判定→拆解→仿写→核验→重画配图→排版→推进草稿箱」的完整流水线。
  用户发送 mp.weixin.qq.com 文章链接并说「仿写/学习这篇/照着写一篇」，或要求
  「排版美化后推送到公众号草稿箱」时使用。开写前先判这篇是否值得仿（案例壁垒型不硬仿）；
  内含抓文、核文献、配图后处理、HTML 排版、草稿管理、推送前自检脚本；写作口径走
  doubao-wechat-writing，视觉走 doubao-creative-design，推送走 doubao-wechat-writing 官方接口脚本。
---

# 推文仿写流水线

目标不是洗稿，而是**学到原文骨架再写一篇自己的**：结构可以像，事实必须真，配图必须重画。

## 能力路由（别重复造轮子）

| 环节 | 用什么 | 说明 |
| --- | --- | --- |
| 写作方法、五类文风、公众号运营口径 | `doubao-wechat-writing` | 主控写作 Skill，本流水线只负责把它接进流程 |
| 配图生成 / 图生图 | `doubao-creative-design` 的图像规则 → `image_edit` | 科普信息图先读其 `references/infographic.md`，长图文参考 `social-long.md`；参考图进 `image_edit`，提示词按 grounding 与参考图规则写 |
| 已有图片瘦身 / 抠图 / 清晰度评估 | `byted-mediakit-image` | `slim-image` 压体积、`probe-image-metadata` 查尺寸、`remove-image-background` 抠图；裁剪缩放仍用 PIL |
| HTML 排版与浏览器截图验收 | `html` Skill 的 `shot.py` | 渲染截图、查控制台报错与裂图 |
| 选题、标题日历、A/B 标题 | `doubao-headlines-calendar` | 系列选题规划时调用 |
| 去 AI 味、口语化返工 | `doubao-human-signal` | 稿件被说"太假/太模板"时调用 |
| 一稿多发、跨平台改写 | `doubao-multiplatform-rewrite` | 同一篇要同时出短视频脚本/微博等版本时调用 |
| 拆骨架思维导图 | `processon-mindmap` | 原文结构复杂、章节多（≥7）时画一张再仿写 |
| 正式成稿归档 | `lark-doc` | 正式稿先落一份飞书在线文档，再走推送 |
| 联网检索、背景与数据补证 | 博查搜索 | 与 Crossref 核验互补；中文政策/数据/本土研究走这条并回权威原文 |
| 扫描件 / 图片 OCR 备选 | `xparse-parse`、`camscanner-mcp` | docling 跑不动时的兜底 |
| 仿写适配度判定 | `references/remix-fit-assessment.md` | 开写前闸门：五维度判 🟢/🟡/🔴，结论落 `fit.md` |
| 合规红线与口径降级 | `references/compliance-tones.md` | 成稿前对照：相关≠因果、不绑性别、不承诺分数、去 AI 味清单 |
| 选题库存档 | `references/topic-backlog.md` | 🟡/🔴 角度回写沉淀，满足补位条件后重启 |

## 账号档案

开工前读取 `references/account-profile-v2.md`、`references/persona-positioning.md` 和 `references/persona-voice-guide.md`：定位、口吻、边界、视觉口径、固定栏目都在里面。
档案里带 ⟨⟩ 的待确认项，首次跑通后补全；之后每篇直接复用，不再反复问。

## 流水线

**⓪ 素材侧：先判类型再选解析器**

| 素材类型 | 用什么 | 说明 |
| --- | --- | --- |
| docx / pptx / xlsx / epub / 普通 HTML | 当前环境可用的文档解析工具（如 markitdown） | 先确认工具已安装、版本可用，再解析；不可用时改用豆包文件读取能力或其他已验证工具 |
| 复杂版式 PDF、扫描件、含表格图的 PDF | 当前环境可用的 PDF/OCR 工具（如 Docling） | 先检查文本层、表格和图片；工具未安装或解析失败时如实记录，不假设模型已缓存 |
| 公众号文章链接 | `fetch_article.py`（见 ①） | 保留 mmbiz 图片位置与下载 |
| 抓取脚本失败的普通网页 | 当前可访问的浏览器/网页读取工具 | 先尝试豆包当前可用的网页读取能力；第三方解析服务仅在用户环境已配置、内容适合外发且可访问时作为可选项，不得写死代理、端口或服务地址 |

解析工具不是 Skill 的通用前置条件。不得假设用户已安装 Docling、已缓存模型或具备固定代理；每次运行记录实际工具和失败状态。

**⓪.5 仿写适配度判定（开写前闸门，不可跳过）**

抓到原文后、拆骨架前，先读 `references/remix-fit-assessment.md`，按五个维度判档位，结论写进工作目录 `fit.md`：

- 🟢 可仿写：概念/机制/综述型，案例仅举例，证据可核验 → 进 ①
- 🟡 改造后可仿写：案例壁垒重，先选替代路径补位，评估成立后再写 → 交用户确认
- 🔴 不建议仿写：抽掉一手案例后空壳、素材不可复刻、合规风险高 → 只留选题角度，不写整篇

判定为 🟡/🔴 的，把可复用角度按 `references/topic-backlog.md` 字段回写存档，不直接丢弃。
判定未出、用户未拍板前，不进入 ② 拆骨架。

**① 抓文抓图**

```bash
python scripts/fetch_article.py "<文章链接>" <工作目录>
```

产出 `article.md`（`::img N` 占位符保留图片位置）、`article.json`、`images/imgNN.*`。
读完正文后逐张 Read 原图，记下：配色、构图、有没有数据图、哪张是封面位。

**② 拆骨架，不抄句子**

写 `outline.md`：钩子、章节分工（机制/证据/方法/案例）、图表位、收尾方式；顺带列 2–3 个标题备选（可借 `doubao-headlines-calendar`）。
仿写按功能位重写，句子必须自己造；原文大段文字不得整段搬运。

**②.5 成稿合规与口吻自检**（写完正文、配图前过一遍 `references/compliance-tones.md` 清单）：
事实出处、相关≠因果、不绑性别/群体、无分数疗效承诺、无真实个案搬运、产品露出 ≤1 处、长短句交替无空话词；被反馈"太假/太模板"时调 `doubao-human-signal` 返工。

**③ 核验事实（不可跳过；Crossref 仅作可选元数据辅助）**

如当前网络可访问，可运行 verify_refs.py 获取候选书目元数据；它不是论点核验工具，也不是必需依赖。

- 命中只表示存在一个可能的书目候选，必须回到原始论文页面/全文核对题名、作者、年份和 DOI。
- 未命中或服务不可访问不代表研究不存在；改用大陆可访问的期刊官网、机构库或用户合法提供的文献核验，并记录降级状态。
- 是否支持正文论点，必须逐条在 claim_matrix.csv 记录原始证据位置、研究对象/设计、支持程度和局限；Crossref 不证明论点成立，也不评价研究质量。
- 中文政策、统计和本土研究必须回到政府/主管部门/原始发布机构来源核验。
- 核验口径与红线逐条对照 references/compliance-tones.md。

**④ 重画配图**

0. 先读 `references/style-langmu.md`：配色/版式/插画分工/模块库/提示词底座/偏差清单都在里面；出图前对照偏差清单逐条核对。
1. 原图先 `FileBatchUpload` 拿 URL，作为 `image_edit` 的参考图（参考图 ≤10 张，逐张说明用途）
2. 提示词写"重画"而非"改字"：保持版式结构与配色语言，元素与文字全部重新绘制
3. 竖版信息图 3:4，封面 2.35:1；每张单独请求
4. **出图立刻下载到 `images/`**——生成结果 CDN 链接会过期
5. 后处理：

```bash
python scripts/img_prep.py batch <images目录>       # 正文图：宽≤1080，<2MB
python scripts/img_prep.py cover <原图> <cover.jpg> # 封面：1080×460 居中裁
```

清晰度存疑再用 mediakit `evaluate-image-quality`；需要抠图用 `remove-image-background`。

**⑤ 排版**

```bash
python scripts/md2wechat_html.py <稿件.md> <preview.html> [zen|study_blue|minimal]
```

- `study_blue` 教育/脑科学默认；`zen` 认知/生活方式；`minimal` 观点评论
- 公众号编辑器会剥离 `<style>` 与 class，**所有样式必须行内**
- 需要金句卡、对照表等定制组件时手写 HTML 片段，图片写本地路径
- 排版后截图验收：

```bash
python3 "<html Skill>/scripts/shot.py" <preview.html> <桌面.png>
```

**⑥ 自检 → 清理旧草稿 → 推送**

```bash
python scripts/verify_html.py <preview.html> [章节数]    # base64 残留 / 缺图 / 章节数
python scripts/draft_admin.py list                       # 看现有草稿
python scripts/draft_admin.py delete --title "旧稿完整标题" --yes  # 唯一精确匹配并经确认后才删除
```

推送用 `doubao-wechat-writing` 的官方脚本，不要自写接口：

```bash
python "<wechat-writing Skill>/scripts/wechat_mp_api_publish.py" create-draft --payload payload.json
```

`payload.json` 关键字段：

```json
{
  "title": "标题（≤64 字，先跑 headlines-calendar 出 2–3 个备选）",
  "author": "认知方舟脑科学",
  "digest": "摘要 ≤54 字，不给会被自动截取",
  "content_html": "<读取 preview.html 全文>",
  "cover_path": "/abs/path/cover.jpg",
  "need_open_comment": 1
}
```

推完回读校验，把草稿预览链接交给用户。**正式发表必须用户明确确认**，脚本有 `confirm_publish` 闸门，不得绕过。

## 环境与工具配置（按当前设备实际情况填写，不是通用前置条件）

- 本机脚本需要 Python 3；具体版本、虚拟环境、解析器路径由部署者在本机记录并验证，不在 Skill 中写死用户目录。
- 搜索优先使用豆包工作台在当前大陆网络下实际可用的浏览器/搜索能力；海外数据库、代理、Jina Reader 均为可选项，不可用时走合规降级。
- PDF/扫描件使用当前环境可用的文档解析工具；解析失败时标注未解析部分，不得脑补。
- 公众号凭据仅存官方工具要求的本机安全配置目录，不进入仓库、稿件或日志；不得在文档中记录真实密钥。

## 前置条件（按任务类型启用）

- 研究、写作、配图和排版不需要公众号 AppID/AppSecret，也不需要配置微信 IP 白名单。
- 只有在用户明确要求连接公众号草稿箱、且所用官方工具要求公众号接口凭据时，才按该工具的本地配置说明设置凭据与 IP 白名单。
- 凭据不得写入仓库、提示词、稿件或日志；若用户未完成授权配置，只交付排版文件，不尝试调用公众号接口。

## 交付清单

- 正文 Markdown、`images/` 配图目录、`cover.jpg`
- 排版预览截图、草稿链接
- 待核项清单（未核验的说法、存疑数据）
- `fit.md` 适配度判定记录；🟡/🔴 角度已回写 `references/topic-backlog.md`
- 多版本保留 `v1/ v2/`，不覆盖上一版

## 常见坑

- 抓文 302：脚本已带 UA；仍失败通常是文章被删或需登录态
- mmbiz 图片必须带 `Referer: https://mp.weixin.qq.com/` 才给下载（脚本已带）
- 微信正文支持 `<figure>`、`border-radius`，不支持外部 CSS 与 JS
- 草稿 media_id 每次新建都变；换新稿前先删旧稿
- 生成图链接会过期，落地后再进 HTML


---

# V2.0 多账号主动运营扩展（必须执行）

## 人设与账号路由（先于所有步骤）

每次任务先读取 references/persona-positioning.md、references/persona-voice-guide.md 和 references/account-profile-v2.md。
- youth_learning：青少年个人专家型账号，以脑科学、教育研究和团队专业支持为依据；不得虚构个人履历、从业年限、资质或一线服务经历。
- senior_life：中老年机构专业型账号，以认知方舟的养老政策研究、康养/适老化资料和团队专业支持为依据；不得虚构机构资历、专家背书、项目或服务能力。
- senior_brain：中老年脑健康专题；沿用机构身份时必须保持健康科普边界。
- brain_science_general：跨年龄脑科学科普，不自动套用个人专家或机构服务人设。
若用户未指定账号，依据主题建议账号并说明理由；跨账号内容必须分别调整读者、视角和 CTA，不得复制同一篇。
## 主动选题模式（无需用户提供原文链接）

当用户说“找选题/本周选题/主动选题/给我选题”或未提供文章链接但希望创作时：
1. 读取 `references/topic-discovery.md`；
2. 分账号检索近 7 天、近 30 天和常青问题，主动搜集官方政策、学术论文、权威机构材料及脱敏读者问题；
3. 每个候选保留来源标题、原始 URL、发布日期、发布机构、适用地区、核验日期；
4. 搜索摘要只作线索，必须打开原始来源核验；找不到原文标记“待核”，不得编造；
5. 按 100 分制评分，执行淘汰条件；先交候选清单给用户确认，再进入成稿；
6. 没有可靠新进展时明确报告“本周无可验证的新进展”。

## 中老年政策与生活内容强制路由

凡涉及养老金、社保、退休待遇、养老机构、康养服务、适老化改造、养老用品，必须先读取 `references/senior-policy-verification.md`。政策稿必须核实地区、对象、条件、金额、发布日期、实施日期和有效状态，并回到政府/主管部门官方原文。不可将地方政策泛化为全国政策，不可把征求意见稿写成已实施政策。金融收益、保本、虚假代办、资质背书和未经证实排名均为阻断项。

## 中老年脑健康强制边界

健康科普不得根据文章、自测题或评论区信息诊断个人；不得承诺预防、逆转或治愈认知障碍/痴呆。区分正常老化、风险因素、相关性证据和临床诊断。持续或进行性认知变化提示正规医疗评估；突然出现意识、语言或肢体异常提示及时急诊评估。研究证据不足时明确局限。

## 文章创作与原有流水线

V2.0 不删除原有“抓文→适配度→拆解→核验→重画配图→HTML→自检→草稿箱”能力。用户给出原文链接时，仍执行原有适配度闸门；不得把“主动选题”变成洗稿。主动发现的选题以独立研究、独立结构和独立表达完成。

## 数据复盘模式

当用户提供后台 CSV 或要求复盘时：
1. 读取 `references/analytics-review.md`；
2. 按账号与平台分组，先检查统计口径、时间范围、缺失值、投流等外部因素；
3. 可运行 `python scripts/analytics_report.py metrics.csv report.md` 生成基础报告；
4. 不直接横向比较不同平台绝对数值；样本量不足只记录观察；
5. 给出保留/停止/实验动作、假设、成功指标与停止条件；
6. 评论与读者问题脱敏后回流选题库。

## 发布安全

草稿创建、删除、正式发布均保持原有安全闸门。不得自动正式发布；必须由用户明确确认。删除旧草稿前先列出匹配项并取得用户确认。任何凭据、token、读者个人信息、未成年人可识别信息不得写入仓库。




# V2.1 深度研究与写作增强（必须执行）

## 工作平台与网络策略
豆包为默认执行平台。每次运行先读 `references/mainland-network-compatibility.md`。核心流程不得依赖海外模型 API 或海外数据库可用性；国内可访问官方来源、期刊/机构公开资源和用户合法提供的文献优先。无法访问必须记录，不得伪称检索成功。Skill 只定义工作流，不保证豆包账号已具备某项搜索/浏览器/本地文件权限。

## 深度研究闸门（写作前强制）
1. 读取 `references/research-workflow-v2.1.md`。
2. 对原文/资料进行深度解析，建立 `source_analysis.md`，包括论证结构、数据、术语、研究设计、证据链、疑点和读者价值。
3. 建立 `claim_matrix.csv`，将每个独立数字、事实和推论拆成可核验的原子主张。
4. 先大陆优先检索：政府主管部门、国内期刊/大学/科研机构公开资源、统计部门及用户提供的合法文献；海外公开数据库仅作可选补充。
5. 对关键主张评价研究设计、样本、随访、结局、效应量、局限和适用边界。Crossref 只核元数据，不代表研究质量。
6. 生成 `search_log.md` 和 `research_report.md`。区分全文已读、仅摘要、仅元数据、无法访问；记录检索日期和检索式。
7. 研究报告完成前不得进入正式写作。高风险医疗/药物/诊断和政策待遇/资格/机构资质设置人工或专家复核闸门。

可用 `python scripts/init_research_run.py <目录> --account <account_id>` 初始化研究资料夹。该脚本只创建空白模板，不联网、不生成证据、不代表研究完成。

## 深度写作模块（必须执行）
写作前读取 `references/deep-writing-system.md`，并完成 `editorial_brief.md`：明确目标读者、表层/深层问题、中心论点、知识增量、关键证据、叙事张力、读者行动和不写内容。再选择合适的论证结构，不强制总分总。

文章必须具备：概念澄清、机制解释、证据辨析、多层视角（仅在相关时）、合理反方/替代解释、现实转译。每一章节承担独立论证功能；避免术语堆砌、空洞鸡汤、重复观点、伪造案例和夸张标题。深度来自解释与论证，不来自无必要的篇幅。

青少年文章须综合考虑认知发展、睡眠、压力、动机、教学设计和家庭/学校环境；不承诺提分、不诊断。中老年脑健康文章须区分正常老化、风险因素、症状与诊断；不承诺预防/逆转/治愈。政策养老文章按原有政策核验规范执行。

## 编辑审稿闸门
正文完成后读取 `references/writing-review-checklist.md`，输出 `review_report.md`。审查立意、论证结构、证据映射、研究局限、语言表达、账号专属风险。核心事实无来源、引用不支持论点、高风险事项未复核、虚构案例或侵权搬运时，禁止进入公众号草稿。

## 修改闭环与最终版本闸门（必须执行）
每次审稿后必须读取 `references/revision-control-and-acceptance.md`。为每条审查意见分配唯一 issue_id，写入 `issue_register.csv`；正文每次修改另存为 `draft_v2.md`、`draft_v3.md` 等，不覆盖旧版。标记“已修复”必须提供最终版本中的段落/句子定位和对应 claim_id（适用时）。完成修改后，必须重新读取最终版正文、论点矩阵、参考文献和全部审查意见，重新审稿；不得沿用旧版“通过”结论。任一 P0 阻断项未关闭，或最终版与审查报告不是同一版本，禁止进入草稿箱。

## 每篇文章交付目录新增
- `source_analysis.md`
- `claim_matrix.csv`
- `search_log.md`
- `research_report.md`
- `editorial_brief.md`
- `review_report.md`
- `issue_register.csv`：审查意见编号、严重级别、修复状态和最终定位
- `final_acceptance.md`：绑定最终 draft 版本的复审结论

原有抓文、图片、排版、草稿箱与发布确认安全闸门保持不变。

# V2.1 专家型人设与咨询承接（必须执行）

写作前读取 references/persona-positioning.md、references/persona-voice-guide.md、references/expert-experience-library.md、references/persona-content-strategy.md、references/consultation-conversion.md 和 references/persona-review-checklist.md。

## 本次确认的人设配置
- 青少年公众号：个人专家型表达，专业依据为脑科学研究、教育研究和团队专业支持；默认账号 youth_learning。建议定位为“青少年成长与家庭教育问题研究者/脑科学与学习力科普作者”，不得写成未经证实的数十年一线问题解决师。
- 中老年公众号：认知方舟机构专业型表达，专业依据为养老政策研究、康养/适老化资料和团队专业支持；默认 senior_life，脑健康专题可用 senior_brain。不得虚构机构年限、项目数量、专家背书、服务案例或资质。
- 若用户后续确认真实姓名、履历、证书或服务能力，才可将其写入人设素材库；未确认一律使用中性介绍。

## 私信承接
默认路径为“文章提供价值 → 自愿私信 → 澄清需求 → 判断服务范围 → 介绍真实服务或合适转介”。CTA 应与文章主题相关，不强制每篇都设置；不得制造焦虑、承诺效果或暗示免费诊断。不得收集无关敏感信息，未经同意不得转发私信或公开读者故事。

正文完成后，除研究审稿清单外，还必须通过 persona-review-checklist.md。身份、资质、案例、服务能力不实，或医疗/政策承诺、商业关系未披露、隐私处理不当时，禁止进入草稿箱。