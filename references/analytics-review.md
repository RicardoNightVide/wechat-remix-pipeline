# 内容数据复盘规范（V2.0）

按“内容 × 账号 × 平台 × 发布日期”记录。建议 CSV 字段：`date,account,platform,topic,pillar,format,impressions,reads,likes,comments,shares,favorites,new_followers,profile_visits,link_clicks,leads,conversions,production_hours`。优先使用平台后台数据；缺失值留空，不用 0 代替未知。

## 核心指标
- 阅读/播放率 = reads / impressions（口径可比时）。
- 互动率 = (likes + comments + shares + favorites) / reads。
- 分享率 = shares / reads。
- 关注转化率 = new_followers / reads（平台口径不支持则标不可比）。
- 线索转化率 = conversions / leads。
- 单位产能：内容数/制作工时、每篇有效互动；不以单一播放量评价编辑质量。

## 复盘步骤
1. 检查统计周期、平台口径、缺失值、投流/抽奖/达人转发等外部因素。
2. 按账号、栏目、形式、标题类型、发布时间分组；样本不足不下强结论。
3. 比较账号自身 7/30 天与历史基线，不跨平台直接比较绝对数值。
4. 拆解 Top/Bottom 内容的读者问题、开头、证据、结构、标题封面和互动引导。
5. 输出保留/停止/实验；每次只改少量变量，并定义假设、成功指标、停止条件。
6. 评论问题脱敏后回流选题库。

## 周报字段
周期、账号、平台、样本数、数据来源、缺失字段、曝光/阅读/互动/分享/关注/线索/转化/工时、栏目表现、内容诊断、结论置信度、下周实验。

禁止把单篇爆款当稳定规律、把相关性写成因果、隐去投流因素，或用点赞数替代关注/线索/业务结果。
