# 游戏全流程研发责任与解锁顺序

本文件仅安排**指挥任务**，不包含模拟执行记录、已批准画面或工程成果。`TASK_QUEUE.json` 是任务及状态唯一来源；`PAGE_TO_TASK_COVERAGE.json` 是页面主责任映射。

| 领域 | 主要任务 | 开工条件 | 预期交接 | 不能冒充的结果 |
|---|---|---|---|---|
| 全局玩法边界 | PRODUCT-CORE-001 | 可评估签发 | 已批准规则索引、合法/异常行为 | 设计文件≠玩法实现 |
| 首次建族 UX | FOUNDING-UX-001 | PRODUCT-CORE-001 正式签收 | 七页交互/状态/数据槽位 | 页面规格≠可用建族系统 |
| 建族数据与事务 | FOUNDING-DATA-001 | PRODUCT-CORE-001 正式签收 | 史族线索/预览/命名接口与安全协议 | 接口设计≠后端运行 |
| 真实宗族世界 | FAMILY-STATE-001 | PRODUCT-CORE-001 正式签收 | 世界时间、宗族演化、世系和纪事边界 | 数据模型≠史料与模拟已验收 |
| 宗族/地图 UX | FAMILY-UX-001 | FAMILY-STATE-001 正式签收 | 七页页面契约与史地阻塞项 | UI 设计≠历史地点已准入 |
| 入局与人物预览 | UX-001 / DATA-001 | 原任务依赖保持 | 高密度名册、快照和入局事务交接 | 4页基线≠整个游戏完成 |
| Run 规则 | RUN-RULES-001 | PRODUCT-CORE-001 / DATA-001 签收 | NPC、因果、事件、生命周期契约 | 规则草案≠运行时实现 |
| Run 视觉交互 | RUN-UX-001 | RUN-RULES-001 签收 | 六页局内场景与交互交接 | 原画≠可交互场景 |
| Run 结算可信性 | RUN-SETTLEMENT-001 | RUN-RULES-001 / FAMILY-STATE-001 签收 | 重放、幂等、白名单阻塞及安全测试计划 | 测试计划≠正式合法结算 |

## 始终有效的签收限制

- **只有证据门禁通过的外部签收**能解锁正式下游；静态 `READY`/`BLOCKED` 不证明执行。
- 页面任务签收只是设计/交接签收。对应生产 UI 与 获批完整场景母版仍需要单独的视觉批准、实际构建、真机运行和独立 QA，不可因为本表覆盖 24 页就宣布全游戏完成。
- 历史地点和版权许可、入局成本/资格、世界时钟倍率、Run 奖励/结算白名单继续受现行待批准事项约束。
- 未启动的后续模块可以先审规格，但不能以审规格代替工程进度；工程实现应在单独仓库按批准基线分阶段签发，新增任务须获协调审批。

## 生产阶段特别说明

`PAGE_TO_TASK_COVERAGE.json` 的 24/24 只代表设计责任覆盖。正式生产须执行 `PRODUCTION_RELEASE_RULES.md` 和 `PRODUCTION_READINESS_MATRIX.json`，逐域核验外部签收、视觉/历史/业务审批及真实运行证据。首批 `CLIENT-001` 只承担入局两页组件验证，其通过不代表整个游戏客户端完成。

## 首批签发与测试范围一致性

`PRODUCT-CORE-001` 已列为无依赖的首批可评估签发任务，不能因为首批工作单遗漏而延后到其他域设计完成后才启动。`QA-PLAN-001` 只承担入局测试规划，不代表其他三条研发主线已具备 QA 生产准入。每条主线必须在正式工程任务签发前获得各自测试计划的独立签收。


## 研发交付责任缺口与下一批任务候选（待审批）

以下是对当前 17 项**静态任务定义**的覆盖审计，不是已有任务、已获批任务 ID 或已签发记录。`PAGE_TO_TASK_COVERAGE.json` 的 24/24 只说明页面设计主责任，不说明工程/美术制作/四域 QA/集成/发行已经有人实际接单。

| 工作域 | 当前已定义的设计或试点任务 | 后续必须正式形成的工程交付 | 独立验收最小证据 | 缺口处置 |
|---|---|---|---|---|
| 首次建族 | `PRODUCT-CORE-001`、`FOUNDING-UX-001`、`FOUNDING-DATA-001` | 客户端七页与建族权威事务；氏族候选审核数据 | 端到端建族与错误恢复、事务幂等、隐私与史料审查、独立 QA | 新建建族工程与专属 QA 计划任务 |
| 真实宗族 | `FAMILY-STATE-001`、`FAMILY-UX-001`、`ART-001`、`HISTORY-001` | 世界时钟读取、族谱投影、宗族首页、地图/共享乡里、成员状态演化 | 时间与世系一致性、地点准入、共享场景复用、离线恢复及独立 QA | 新建宗族客户端/数据落地与专属 QA 计划任务 |
| 入局 | `UX-001`、`DATA-001`、`VISUAL-BASELINE-001`、`CLIENT-001`、`QA-PLAN-001`、`QA-001` | `CLIENT-001` 仅两页试点；完整随机/指定卡/核验入局服务与其余入局页面仍须独立生产范围 | 权益鉴权、随机资格、快照身份、重复请求、ENTRY_CONFIRM 和端到端实测 | 对既有试点与完整入局生产分开立项 |
| 独立人生 | `RUN-RULES-001`、`RUN-UX-001`、`RUN-SETTLEMENT-001` | 场景运行、NPC 自主行为、情境抉择、Run 事件、可信终章结算 | 隔离与回放、合法结算、因果一致性、场景连续性、独立 QA | 新建 Run 引擎/客户端实现与专属 QA 计划任务 |
| 跨域共用 | `ART-001`、`HISTORY-001`、`OPS-001` | 公共 UI 组件正式资源、完整场景母版必要分层资产、历史数据入库、双端构建与整体集成 | 正式资产来源、跨屏视觉一致、性能/包体/弱网、微信/抖音真机以及独立集成 QA | 独立建立资源生产、集成与平台交付任务 |

### 待审批候选任务包（不得直接写入 `TASK_QUEUE.json`）

| 候选标识（非正式 taskId） | 建议负责角色 | 必须先核实的交接输入 | 交付物与验收性质 |
|---|---|---|---|
| `FOUNDING-QA-PLAN-PROPOSAL` | qa-agent | `FOUNDING-UX-001`、`FOUNDING-DATA-001` 设计成果 | 首次建族专用测试矩阵；仅设计验收 |
| `FAMILY-QA-PLAN-PROPOSAL` | qa-agent | `FAMILY-STATE-001`、`FAMILY-UX-001`、适用史料门禁 | 真实宗族和地图专项测试矩阵；仅设计验收 |
| `RUN-QA-PLAN-PROPOSAL` | qa-agent | `RUN-RULES-001`、`RUN-UX-001`、`RUN-SETTLEMENT-001` | 独立人生、回放与终章专项测试矩阵；仅设计验收 |
| `FOUNDING-PRODUCTION-PROPOSAL` | client-agent / backend-agent（需拆成单一 owner 的正式任务） | 建族设计合同、业务审批、视觉母版、建族 QA 计划 | 七页与权威创建事务；真实运行验收 |
| `FAMILY-PRODUCTION-PROPOSAL` | client-agent / backend-agent（需拆分） | 世界/宗族数据契约、视觉场景基线、地点许可、宗族 QA 计划 | 宗族主界面、谱系、地图、演化接口；真实运行验收 |
| `PRE-RUN-PRODUCTION-PROPOSAL` | client-agent / backend-agent（需拆分） | 现有两页试点、入局数据合同、资格/指定卡审批 | 完整入局入口与 `ENTRY_CONFIRM`、真实授权；真实运行验收 |
| `RUN-PRODUCTION-PROPOSAL` | client-agent / backend-agent（需拆分） | Run 规则与可信结算合同、场景资源、Run QA 计划 | 局内运行交互和可信终章；真实运行验收 |
| `SHARED-ASSET-PRODUCTION-PROPOSAL` | art-agent | `ART-001`、视觉基线和正式可复用资产规格 | UI Prefab/场景图层/人物资源及复用证据；美术及运行双门禁 |
| `HISTORICAL-DATA-RELEASE-PROPOSAL` | research-agent | `HISTORY-001` 证据链、来源许可与地点判定 | 已批准史料/地点白名单及可审计数据交付；史料验收 |
| `CROSS-DOMAIN-INTEGRATION-PROPOSAL` | coordinator（生产执行须再按实际专业拆分） | 四域各自获批且具备可测构建 | 跨域事件/返回/存档/世界时钟/权限联测与问题归属；集成验收 |
| `PLATFORM-RELEASE-QA-PROPOSAL` | qa-agent | 独立集成通过、目标平台构建及发布规则 | 微信/抖音设备矩阵、性能、弱网、包体、版本追溯与回归；运行验收 |

候选标识只为产品/协调者审核讨论。正式新增时必须遵循 `CHANGE_CONTROL.md`：为每一个正式任务设置**唯一** `ownerRole`、明确 `dependsOn`、`references`、`screenIds`、`requiredEvidenceKinds`、证据类别、独立审核人及可执行验收；禁止把上述含双角色的候选直接复制进任务队列。未批准前原 17 项、其状态和依赖全部保留。

### 下游成果的交接合同（强制核对）

每个领域的设计/契约签收需交付给对应工程 Agent 的**可引用基线**：源任务及验收事件 ID、批准的输入/输出字段与版本、UI 状态/路由、数据权威边界、资产/场景引用、未决事项及适用阻塞、异常/安全/回退场景、可复核的 QA 预期。接收方必须对照引用逐项确认；缺一个关键输入，应当保持受影响的生产任务 `HOLD`，而不是自行补规则。`DESIGN_ACCEPTED` 不自动意味着 `PRODUCTION_READY`。


## 下一批候选依赖审查（仅用于变更审批，不是正式派单）

本节将上文 11 个概念候选收敛为 **15 个单一负责角色的待批准工作项**。以下 `proposalKey` 是讨论用标识，**不是正式 `taskId`**；依赖仅指可追溯、完成对应证据门禁的上游签收，不能因文件存在自动解锁。总指挥批准后方可逐项按 `CHANGE_CONTROL.md` 生成正式任务，并另行指定独立审核者。

| proposalKey（非正式任务 ID） | 唯一建议 ownerRole | 必须先有的签收输入 | 输出与主要验收级别 |
|---|---|---|---|
| `FOUNDING-QA-PLAN-P` | qa-agent | `FOUNDING-UX-001`、`FOUNDING-DATA-001` | 建族异常路径/隐私/事务测试计划；设计审查 |
| `FAMILY-QA-PLAN-P` | qa-agent | `FAMILY-STATE-001`、`FAMILY-UX-001`、`HISTORY-001` 的地点差距审查 | 世界时钟/世系/地图专项 QA 计划；设计审查 |
| `RUN-QA-PLAN-P` | qa-agent | `RUN-RULES-001`、`RUN-UX-001`、`RUN-SETTLEMENT-001` | Run 回放/结算/隔离测试计划；设计审查 |
| `FOUNDING-BACKEND-P` | backend-agent | `FOUNDING-DATA-001`、`FOUNDING-QA-PLAN-P`，且建族规则/隐私批准 | 本地建族共享事务契约及必要公共授权接口；运行验证 |
| `FOUNDING-CLIENT-P` | client-agent | `FOUNDING-UX-001`、`FOUNDING-QA-PLAN-P`、`FOUNDING-BACKEND-P` 的接口基线、获批视觉资产 | 七页可操作客户端、本地建族事务及接口联调；运行验证 |
| `FAMILY-BACKEND-P` | backend-agent | `FAMILY-STATE-001`、`FAMILY-QA-PLAN-P`，世界时钟/演化规则批准 | 可信世界时间接口、端侧宗族补算共享契约；运行验证 |
| `FAMILY-CLIENT-P` | client-agent | `FAMILY-UX-001`、`FAMILY-QA-PLAN-P`、`FAMILY-BACKEND-P` 的接口基线、地图与视觉准入 | 宗族/地图页面、端侧补算与存档、共享场景联调；运行验证 |
| `ENTRY-BACKEND-P` | backend-agent | `DATA-001`、`QA-PLAN-001`，随机资格/指定卡/入局授权规则批准 | 本地入局共享事务契约及必要公共权益核验；运行验证 |
| `ENTRY-CLIENT-P` | client-agent | `UX-001`、`QA-PLAN-001`、`VISUAL-BASELINE-001`、`CLIENT-001` 的实测试点、`ENTRY-BACKEND-P` 接口基线 | 随机/指定入口、本地 ENTRY_CONFIRM 事务与异常态；运行验证 |
| `RUN-BACKEND-P` | backend-agent | `RUN-RULES-001`、`RUN-SETTLEMENT-001`、`RUN-QA-PLAN-P`、`FAMILY-STATE-001`，结算白名单批准 | 本地 Run 与结算共享契约、获批公共重放核验；运行验证 |
| `RUN-CLIENT-P` | client-agent | `RUN-UX-001`、`RUN-QA-PLAN-P`、`RUN-BACKEND-P` 接口基线、共享场景与人物资产批准 | 端侧 Run 模拟、场景交谈抉择、终章及本地结算存档；运行验证 |
| `SHARED-ASSETS-P` | art-agent | `ART-001`、`VISUAL-BASELINE-001`，适用视觉审批 | 统一组件母版、场景可拆分资源、人物身份资产；美术及运行双验收 |
| `HISTORICAL-RELEASE-P` | research-agent | `HISTORY-001`、史料/商用许可审批 | 历史地点与数据准入清单；史料审查，不等于地图实现 |
| `INTEGRATION-EXEC-P` | client-agent | 四域对应客户端/后端交付有可测构建，`SHARED-ASSETS-P`、`HISTORICAL-RELEASE-P` 适用成果签收 | 跨域导航/状态/断线与资源联调构建；运行验证；总指挥仅负责调度与审批 |
| `PLATFORM-QA-P` | qa-agent | `INTEGRATION-EXEC-P`、目标平台实际构建与测试批准 | 微信/抖音设备、包体、弱网、性能与回归证据；独立运行验收 |

### 避免过度串行与错误解锁

1. 此表中的客户端依赖后端，**仅要求后端接口基线先签收**以便客户端实现；最终端到端运行验收需双方真实制品。不能把“后端全部上线”作为客户端开始绘制的硬性前提。
2. `FOUNDING-QA-PLAN-P`、`FAMILY-QA-PLAN-P`、`RUN-QA-PLAN-P` 是专业设计交付，不依赖真机成果；可在其上游设计合同签收后并行启动。
3. `SHARED-ASSETS-P` 与 `HISTORICAL-RELEASE-P` 是横向公共依赖：**只针对实际使用该素材或地点的任务**检查批准证据，不应阻塞无关接口/文档设计。历史审核不得替代产品裁决。
4. `INTEGRATION-EXEC-P` 的跨端执行责任建议由一名 client-agent 承担；backend-agent 负责其既有服务任务的接口支持，总指挥负责协调及独立审查组织，避免“一项多人 owner”。
5. 阻塞可归类为：`DEPENDENCY_NOT_ACCEPTED`、`PRODUCT_DECISION_PENDING`、`VISUAL_NOT_APPROVED`、`HISTORY_OR_LICENSE_PENDING`、`EVIDENCE_MISSING`、`ENVIRONMENT_NOT_READY`。这些是指挥判断标签，**不是改写现有任务状态机的事件类型**。
6. 任何候选项不得仅因本表列出而成为 `READY`。正式纳入前需逐项完成 `taskId` 分配、依赖 ID 替换、引用完整性、验收证据种类、独立审查人、变更审批与 Manifest 更新。

### 批准前的指挥结论

- 可作为下一批**设计签发候选**：三项专项 QA 计划，前提是各自设计合同已有外部正式签收。
- 可并行**准备输入材料而不能正式解锁生产**：四域客户端/后端实现候选，以及公共美术和历史数据发布候选。
- 必须晚于对应可测构建：跨域集成执行和平台级 QA；不可凭设计覆盖率声称发布就绪。
- 本包**没有**任何上述 15 项的派单、执行、验收记录；本表不是审批决定。

候选交付的 backend-agent 名称表示接口及共享规则职责，不改变部署位置。实际本地事务、宗族补算及 Run 执行由端侧集成；不默认增加全量云存档、服务端常驻模拟或公共结算服务。候选任务具体目标以 PROPOSED_WORK_ORDERS.json 为准，仍全部待审批。
