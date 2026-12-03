# 千人千面独立人生模拟｜生产交接入口

> **性质**：针对原游戏不变量的实现细化候选；不替代 `CAUSE_AND_CHARACTER_AGENCY.md`、`RUN_STATE_AND_SETTLEMENT.md`、`STATE_BOUNDARIES.md`，不自动成为已批准的运行时 schema 或正式任务。

## 目标

相同地点、同一历史时代，不同人物的知识、责任、关系、经历、愿望、资源与随机流必须造成**行动机会、行动选择、局内事实链及后果**差异；同一族人重复 Run 不继承上次 Run 的可能未来，因独立种子、局内行动和 NPC 演化形成不同人生。仅改名字或预写台词不构成千人千面。

## 阅读顺序

1. `03-GAMEPLAY/CAUSE_AND_CHARACTER_AGENCY.md`：六重背景和因果顺序（权威）。
2. `03-GAMEPLAY/RUN_ENTRY_AND_LIFECYCLE.md`：真实族人抽取与入局（权威）。
3. `03-GAMEPLAY/RUN_STATE_AND_SETTLEMENT.md` 与 `06-DATA-CONTRACTS/STATE_BOUNDARIES.md`：数据域、生命周期和结算（权威）。
4. 本目录 `SIMULATION_PIPELINE.md`、`STATE_AND_KNOWLEDGE_CONTRACT.json`、`AGENT_IMPLEMENTATION_HANDOFF.md`、`EMERGENT_QA_CASES.json`（候选工程交接）。

## 明确禁止

- 固定剧情卡池、主线章节表或预设选项序列驱动人生；不能将事件 ID 当预先写好的故事索引。
- 人物每个时刻由玩家遥控；无重要冲突也强制中断。
- 用人格标签、单一随机数、NPC 服从玩家替代条件与因果。
- LLM 自行编造既定史实、无来源超范围增加历史身份权限、透支角色不可知的信息。
- Run 推动 WorldClock 或将模拟婚姻、死亡、家产写回真实家族。
- 在未批复前固化评分权重、概率、时间倍率、入局成本和结算奖励。

## 历史资料应该提供什么

历史事实与制度约束、时空适用范围、社会关系和资源可用边界；它们用于验证行动合法性和生成世界条件，不是“生成剧情段落”数据库。文本叙述可由状态与事件事实投影形成，不能反过来成为状态真相。
