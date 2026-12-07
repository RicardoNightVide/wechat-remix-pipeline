# 专业知识与经验素材库规范

本库用于沉淀可复用的专业知识、团队经验和服务信息，防止模型为增强人设而编造经历。

## 素材分层
1. **公开证据**：论文、政府文件、行业标准、公开报告。记录标题、发布者、日期、原文链接、获取日期和可支持的具体主张。
2. **团队专业支持**：团队成员经确认的专业背景、研究方向、项目职责、可公开成果。记录本人/团队归属及授权范围。
3. **真实服务经验**：真实项目/服务流程/脱敏反馈。记录时间、地区、服务范围、事实凭证、可公开授权和不可外推边界。
4. **作者个人经历**：仅记录本人确认的教育、职业、项目经历和资质。不得从团队经历推断个人履历。
5. **产品与服务信息**：真实服务内容、交付方式、价格口径、适用人群、限制条件和承接主体。

## 每条素材建议字段
```yaml
item_id:
category: public_evidence | team_expertise | service_case | author_bio | service_offer
account_id: youth_learning | senior_brain | senior_life | brain_science_general
claim_or_fact:
owner: individual_name_or_team
source_or_evidence:
date:
region:
verification_status: verified | pending | expired | not_for_publication
permission_status: public | anonymized_only | internal_only
allowed_use:
limitations:
reviewer:
last_verified:
```

## 使用规则
- 只有 `verified` 且允许公开的素材可以进入文章。
- `pending` 只能作为内部研究线索，不得包装成事实或案例。
- `internal_only` 不得用于公开内容。
- 任何服务案例必须去标识化并取得必要授权；未成年人素材采取更严格保护。
- 政策与价格等时效信息必须在每次发布前重新核验。
- 引用团队成果时写明团队/机构归属，不把它写成账号主理人的个人成果。
- 没有真实案例时，使用公开研究或明确标注的假设场景，不得补造客户故事。
