# 审查意见闭环与最终验收规范（V2.1.1）

本文件解决“审查报告写已修改，但最终稿仍保留旧问题”的闭环缺陷。适用于青少年个人专家型账号、中老年机构专业型账号及通用脑科学内容。

## 1. 每轮任务必须创建的控制文件

每篇研究型文章必须包含：
- `draft_v1.md`：初稿；后续版本依次为 `draft_v2.md`、`draft_v3.md`，禁止覆盖旧版。
- `issue_register.csv`：审查意见台账。
- `final_acceptance.md`：最终版本复审记录。

CSV 表头固定为：

`issue_id,severity,source_file,issue_description,claim_id,required_action,status,final_draft_version,final_location,fix_evidence,reviewer_note`

字段规则：
- `issue_id`：唯一编号，例如 YTH-001、SEN-001。
- `severity`：P0（阻断）、P1（重要）、P2（优化）。
- `source_file`：意见来自哪个研究/审查文件。
- `claim_id`：涉及事实论点时填写；纯语言问题可留空。
- `status`：仅允许 `open`、`fixed`、`not_applicable`、`deferred_with_user_approval`。
- `final_draft_version`：修复实际落入的最终稿版本。
- `final_location`：最终稿章节、段落或可搜索原句。
- `fix_evidence`：简述修改后的实际文本，或说明为何不适用。
不得仅凭审查报告中的“已处理”字样把状态改为 fixed。

## 2. 严重级别

### P0：发布阻断
- 伪造或无法识别的文献、政策、数据、DOI、研究结论；
- 核心事实与原始来源不符，效应量、样本量、年份或政策适用条件错误；
- 医疗诊断/药物建议、养老金待遇/资格、养老机构资质等高风险内容未经必要复核；
- 虚构个人或机构履历、资质、案例、专家背书、服务能力；
- 侵权搬运、未披露商业推广、泄露读者或未成年人可识别信息；
- 最终稿与已审稿件版本不一致，或任一审查意见没有处理状态。

### P1：重要修改
- 关键限定语缺失、证据外推过度、重要研究局限未交代；
- 账号人设偏移、CTA 暗示不具备的服务；
- 题录不完整、引用定位不足、政策说明缺少重要资格条件；
- 结构或解释缺陷明显影响读者理解。

### P2：优化建议
- 语言节奏、标题备选、段落长度、非关键视觉或排版建议。

## 3. 强制执行顺序

1. 初稿保存为 `draft_v1.md`，不得直接覆盖。
2. 读取研究报告、claim_matrix.csv、references.md、review_report.md、persona_review.md、conversion_review.md。
3. 将所有意见逐条登记到 issue_register.csv；不同文件对同一问题重复提出时可合并，但保留所有来源文件。
4. 按 P0 → P1 → P2 顺序修订，产出新版本（如 draft_v2.md）。
5. 对事实类修订重新打开原始来源，核对正文表述、分母、时间口径和适用人群；同步更新 claim_matrix.csv、research_report.md、references.md、search_log.md（适用时）。
6. 每条意见填写最终稿版本、定位和修复证据。不能落实的保持 open；不适用必须说明理由；延期必须有用户明确同意。
7. 最后由审稿流程重新读取“最终稿 + 最新论点矩阵 + 最新参考文献 + issue_register.csv + 全部审查报告”，从头复审。不得只查看 diff 或旧审查结论。
8. 生成 final_acceptance.md，写明确切最终稿文件名、审查日期、P0/P1/P2 未关闭数量、是否允许进入排版/草稿箱。
9. 若 final_acceptance.md 绑定的稿件版本发生任何内容变化，必须重新审查。

## 4. 验收规则

- P0 未关闭：FAIL，不得进入公众号草稿箱。
- P0 全关闭、P1 未关闭：CONDITIONAL；可供内部讨论，不得声称完全通过。
- P0/P1 全关闭，P2 可记录为后续优化：PASS。
- 豆包自评只是辅助记录，不能替代逐条证据核查。
- 对不能访问的来源应明确标记，不可将“搜索摘要出现”写成“已核验原文”。
- 最终验收只适用于内容研究/写作流程，不自动代表抓取、图像生成、HTML 截图、公众号 API、草稿管理和正式发布已通过端到端测试。

## 5. 最终验收报告模板

```markdown
# final_acceptance.md
- Account:
- Final draft:
- Review date:
- Sources re-opened:
- P0 open:
- P1 open:
- P2 open:
- Unresolved items:
- Final result: PASS / CONDITIONAL / FAIL
- Allowed next step: internal review / layout / draft box / blocked
- Reviewer note:
```
