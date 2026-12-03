# 四主线 QA 计划与工程派单交接（增补候选）

本文件用于协调 Agent 确定测试规划责任，不改写原任务的 `dependsOn`、ownerRole 和静态状态，也不宣称已经签发新增 QA 任务。入局已有 `QA-PLAN-001`，其余主线需要按原 `PRODUCTION_RELEASE_RULES.md` 要求在外部任务系统单独规划和签收。

| 主线 | 现有设计/契约来源 | QA 计划必须覆盖 | 何时可签发运行验收 |
|---|---|---|---|
| 首次建族 | `PRODUCT-CORE-001`、`FOUNDING-UX-001`、`FOUNDING-DATA-001` | 当代线索隐私/来源提示、氏族推荐非祖源鉴定、建族事务幂等和异常回滚、页面路由及错误态 | 对应设计/接口真签收、独立 QA 计划签收、正式运行证据存在 |
| 真实宗族 | `FAMILY-STATE-001`、`FAMILY-UX-001`、`ART-001` | WorldClock 权威、族谱一致性、共享院落复用、地点准入、离线与恢复、动态 HUD | 家族状态与视觉/史地适用门禁通过后，按生产规则签发 |
| 入局 | `UX-001`、`DATA-001`、`QA-PLAN-001`、`VISUAL-BASELINE-001` | 随机及指定卡资格、单选身份、同一 personId/visualId、错误态、重复请求与入口核验 | `CLIENT-001` 上游真实签收及运行条件满足后 |
| 独立人生 | `RUN-RULES-001`、`RUN-UX-001`、`RUN-SETTLEMENT-001` | RunClock/RunState 隔离、事件重放、NPC 决策、抉择交互、终章幂等、合法结算白名单 | 结算/因果规则获准且实测交付物具备后 |

**建议外部规划任务名（待审批，不是 TASK_QUEUE 中现存任务）：** `FOUNDING-QA-PLAN-PROPOSAL`、`FAMILY-QA-PLAN-PROPOSAL`、`RUN-QA-PLAN-PROPOSAL`。协调 Agent 应按既有任务新增和变更流程正式处理，不在未获批准的情况下写入静态队列。

## 计划验收与运行验收必须分开
测试计划：列出环境、场景、预期、数据、证据类型、审核责任；可审查通过，但其结果仅是设计交接。
实际运行：提供目标平台/引擎、构建编号、设备、截图或视频、可复现步骤、日志、故障记录，逐项独立签收；缺任一必需项目时不得标 `RUNTIME_ACCEPTED`。

## QA Agent 发现问题的处置
- 规则未获批准 → `BLOCKED_DECISION`，由协调 Agent 交产品负责人审批；不可自行写规则。
- 史地证据不足 → `BLOCKED_EVIDENCE` 或适用的正式阻塞记录，不得自动升级地点状态。
- 视觉母版缺失 → 不解锁受影响生产任务，组织联合视觉基线评审。
- 已有制品不合格 → `CHANGES_REQUESTED` 退回负责 Agent，保留外部证据，不替执行 Agent 修代码或画图。
