# 《华夏世家：汉魏风骨》Agent 唯一执行入口

> **唯一目标：把本包用于《华夏世家：汉魏风骨》微信小游戏的策划、生产、历史内容供给、美术供给和可验收开发交接。** 本包目前提供规范、参考与历史研究数据，不代表源代码、正式美术或可运行游戏已经交付。

## Agent 接包后的阅读顺序

先读 `CURRENT_PRODUCTION_BASELINE.md` 确认本轮生产对象和实际阻塞，再按任务职责阅读下列对应合同；不要求每个制作 Agent 在执行单项任务前通读整个包。

1. **了解开发什么游戏**：`00-START-HERE/GAME_PRODUCTION_BRIEF.md` → `01-GAME-DESIGN/CORE_GAME.md` → `01-GAME-DESIGN/CORE_LOOP_AND_EXPERIENCE.md` → `02-GAME-WORLD/` → `03-GAMEPLAY/`。
2. **了解怎样实施**：`07-ENGINEERING/TECHNICAL_ARCHITECTURE.md`、`06-DATA-CONTRACTS/`、`04-UI-UX/PAGE_REGISTRY.json` 及所需页面契约。
3. **获取历史内容**：`00-START-HERE/CONTENT_AND_ART_DELIVERY_GUIDE.md`、`09-REFERENCES/`；不得把研究样本描述为已批准全季数据。
4. **获取美术资源**：`05-ART-ASSETS/VISUAL_SYSTEM.md`、`ASSET_CATALOG.json`、`SCREEN_VS_SCENE_CONTRACT.md`、`SCENE_ASSEMBLY_CONTRACT.md`；按完整母版确认后拆图；资源只从实际索引与正式白名单读取。
5. **领取工作及签收**：`10-AGENT-OPERATIONS/TASK_QUEUE.json` 是唯一正式任务定义；`AGENT_WORK_ORDERS.md`、`PRODUCTION_RELEASE_RULES.md` 和 `08-QA/ACCEPTANCE.md` 定义验收。
6. **看当前缺口与优先事项**：`00-START-HERE/PRODUCTION_GAP_REGISTER.md` 与 `CURRENT_PRODUCTION_BASELINE.md`。

## 不得变更的游戏方向

- 第一赛季正式名称为「汉魏风骨」，具体起止年份未批准，不得私自写死。
- 主循环是**真实宗族的世界时间演化**与**族人快照开启的独立人生 Run**；模拟中未来不改写真实家族与历史世界线，结算仅按已批准规则处理。
- 玩家从先祖个人视角经历历史处境，家族发展是长期主线；人物非关键时段自主推进，玩家在关键节点做准备、筹划和抉择。
- 入局遵循随机候选与有效指定卡；不允许随意免费点选任一族人。无战争或玩家间实时交互；公共服务主要承担排行榜等公共信息。
- 汉魏历史**可信而非考古复原**：真实人物/年代/制度/大尺度地域关系不随意捏造；建筑、场景、故事允许有标注的游戏化与原创表达。研究门禁按现有合同执行，但不以无限史地研究替代开发。
- UI 页视口 375×812；世界地图和场景素材源画布不受这一比例限制。地图以真实地理坐标导航，生活空间的镜头、表现与装配以 SCENE_ASSEMBLY_CONTRACT 为准；不制作复杂寻路或家族专属背景。

## 交付原则

Agent 应按自己的正式任务交付**可编辑/可执行成果 + 资产或源码 + 引用索引 + 可复现测试 + 阻塞记录**。参考图片、概念图、史料索引、任务定义、结构静态 PASS 均不得冒充正式美术或已实现功能；未批准的数值和策略保持阻塞/可替换接口。

## 千人千面模拟的唯一内容生产原则

历史资料必须提供时代、身份、制度、地域、生活和关系的约束；人物经历须来自自主行动与因果演化，**不得由预写剧情卡、固定剧情选项序列或章节脚本驱动；可复用事务机制定义触发条件、合法意图、期限、NPC回应和后果，由真实局内状态生成实例**。实现交接见 `03-GAMEPLAY/SIMULATION_PRODUCTION/README.md`（实施细化；未决权重与参数仍待批准），原权威玩法和正式任务合同保持有效。历史社会约束供给接口见 `09-REFERENCES/SIMULATION_KNOWLEDGE_CONSTRAINTS/README.md`（候选；不是固定剧情与已审核史实）。 已有史料名录与年代记录的可追溯抽取见 `09-REFERENCES/SIMULATION_KNOWLEDGE_CONSTRAINTS/HISTORICAL_CONTEXT_BINDING_GUIDE.md`（未获运行准入）。

## 当前执行优先级

唯一当前生产范围与优先级见 `CURRENT_PRODUCTION_BASELINE.md`；实际任务签发仍以 `TASK_QUEUE.json` 及真实上游证据为准。美术制作按 `ART_COMMISSION_AND_ACCEPTANCE.md` 展开单次生成输入；工程接包见 `CODEX_KICKOFF.md`。当前资产状态以实际索引和运行白名单为准。

## 权威文件归属与冲突处理

| 事项 | 唯一主依据 | 其他文件职责 |
|---|---|---|
| 产品目标、双循环 | `01-GAME-DESIGN/CORE_GAME.md`、`CORE_LOOP_AND_EXPERIENCE.md` | 简报只导航，不新设玩法 |
| 世界、宗族、地点 | `02-GAME-WORLD/` | 史料提供受审约束 |
| 随机及指定入局 | `03-GAMEPLAY/RUN_ENTRY_AND_LIFECYCLE.md` | 页面与事务执行对应权限链 |
| Run生命周期与结算 | `03-GAMEPLAY/RUN_STATE_AND_SETTLEMENT.md` | 工程仅实现获批跨域规则 |
| 人物因果、自主性 | `03-GAMEPLAY/CAUSE_AND_CHARACTER_AGENCY.md` | 模拟管线为候选实施补充 |
| NPC认知及承诺 | `03-GAMEPLAY/NPC_INTERACTION_AND_COMMITMENTS.md` | 逻辑职责不等于独立系统 |
| 状态及事务 | `06-DATA-CONTRACTS/STATE_BOUNDARIES.md`、`TRANSACTIONS_AND_VERIFIABILITY.md` | 工程实现不得改写业务语义 |
| 页面与路由 | `04-UI-UX/PAGE_REGISTRY.json`、`ROUTE_AND_STATE_CONTRACT.md`、对应 SCREENS | 目录不重复定义路由 |
| UI 风格与空间视角 | `05-ART-ASSETS/VISUAL_SYSTEM.md`、`SCREEN_VS_SCENE_CONTRACT.md`、`MAP_AND_SCENE_CANVAS_POLICY.md` | 页面/任务/QA 引用同一口径 |
| 装配 | `05-ART-ASSETS/SCENE_ASSEMBLY_CONTRACT.md` | 候选样本不批准相机或正式资源 |
| 资源准入 | `10-AGENT-OPERATIONS/VISUAL_BASELINE_GATE.md`（视觉审核）、`13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json`（运行白名单） | 资产目录与同步索引记录来源、状态及文件一致性，不自行授予准入 |
| 历史准入 | `09-REFERENCES/HISTORICAL_CONTENT_GATE.md`、`HISTORICAL_MAP/ADMISSION_RULES.md` | 研究数据不自动升格 |
| 工程技术 | `07-ENGINEERING/TECHNICAL_ARCHITECTURE.md` | 端侧优先；公共验证接口仍待裁决 |
| 任务 | `10-AGENT-OPERATIONS/TASK_QUEUE.json`、`TASK_STATE_MACHINE.md` | 提案、工作单不得新增任务或伪造状态 |
| 验收 | `08-QA/ACCEPTANCE.md`、`10-AGENT-OPERATIONS/PRODUCTION_RELEASE_RULES.md` | 静态校验不代表真机/业务签收 |
| 未决事项 | `00-START-HERE/DECISIONS_PENDING.md` | 未批准的配置显式阻塞；有合法测试替身时可预研 |

发现同域合同存在无法解释的差异，记录待决并按 CHANGE_CONTROL 审批；不得以“新文件优先”推断规则，也不得静默覆盖权威契约。历史证据留原归档，不参与本包执行。

## 资源分发与唯一权威
`MANIFEST.json` 是物理文件清单；`05-ART-ASSETS/RESOURCE_SYNC_INDEX.json` 是实际资源文件投影；`ASSET_CATALOG.json` 是参考/准入状态登记；`CURRENT_ASSET_INDEX.json` 记录独立现代地理研究参考；`ASSET_REVIEW_EXTERNAL.json` 仅登记现存隔离视觉参考真实路径。`13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json` 为正式运行白名单，当前为空。不存在第二套候选运行包或包内历史归档。任务状态/依赖以 TASK_QUEUE 为准，提案不自动签发，工作说明不重复定义任务。世界时间以 WORLD_AND_FAMILY 为准，历史准入以原历史合同为准。

公共组件逐页映射与候选逻辑尺寸：`04-UI-UX/UI_COMPONENT_CONTRACT.json`，检查 `08-QA/VALIDATE_UI_COMPONENTS.py`。不替代页面注册表、视觉验收及资产准入。

专项研究与联测入口：历史行为研究线索集中于现有 `09-REFERENCES/SIMULATION_KNOWLEDGE_CONSTRAINTS/README.md`；人物差异及跨局成长测试要求见 `08-QA/ACCEPTANCE.md`。均为候选，未替换正式合同、任务队列或运行资产白名单。内容制作指南负责输入与验收要求；局部合成覆盖及尚缺生产证据见 PRODUCTION_GAP_REGISTER.md；实际检查结果按 PACKAGE_INTEGRITY.md 对应提交记录核验。首轮范围只读 CURRENT_PRODUCTION_BASELINE.md，不将扩展候选当作首轮任务。
