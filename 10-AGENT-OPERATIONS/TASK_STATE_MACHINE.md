# 任务状态、事件和依赖解锁契约

## 两种数据，禁止混淆
- `TASK_QUEUE.json`：静态工作定义，仅允许 `READY` 或 `BLOCKED`；不是执行事实。
- 经授权的工作区（可复用现有 GitHub Issue/PR）：按 `TASK_EVENT_SCHEMA.json` 记录实际签发、成果提交、测试、审批和返工。事件状态保留；日常仅使用待开发、开发中、待验收、已验收四类展示视图，BLOCKED、AT_RISK 和返工原因显式保留。展示不替代真实事件或改变依赖解锁。**指挥包不预置任何完成记录。**

## 状态流转
`READY → ASSIGNED → IN_PROGRESS → SUBMITTED → IN_REVIEW → ACCEPTED`
- `ASSIGNED` 必须有 `DISPATCHED` 事件和有效签发单。
- `SUBMITTED` 必须有 `SUBMITTED` 事件和交付物/证据索引。
- `IN_REVIEW` 必须指向指定 QA 或专业审核人。
- `ACCEPTED` 必须按 `TASK_QUEUE.json` 中该任务的 `acceptance`、`requiredEvidenceKinds` 和 `evidenceAcceptanceScope`，完成全部适用验收，取得独立审核及有权签收事件；一般任务由协调 Agent 签收，协调 Agent 自身负责的任务由产品负责人签发、独立 QA 签收；不得由执行 Agent 自批。`DESIGN_REVIEW_ONLY` 仅签收设计与契约成果；`RUNTIME_VERIFICATION_REQUIRED` 必须提供适用目标环境的实际运行证据。设计签收不等于运行验收，也不替代正式生产门禁。
- 审核不通过：`IN_REVIEW → CHANGES_REQUESTED → IN_PROGRESS`，保留原事件和证据链。
- 缺少业务审批或历史证据：任何非完成态可进入 `BLOCKED_DECISION` 或 `BLOCKED_EVIDENCE`；解除需新的批准/证据事件，不能自动批准。
- 上游已签收后发现缺陷：新建关联修复任务，将受影响下游标记为 `AT_RISK`（风险标记，不等于任务完成状态），由协调 Agent 决定是否冻结发布。

## 依赖准入
下游任务可签发的必要条件：其 `dependsOn` 中每个任务均有外部 `ACCEPTED` 签收事件，且相关交付物可访问、哈希匹配、版本未过期；所需产品/史料审批门禁另行满足。

任务为 `READY` 仅说明定义完整。依赖满足与否、审批是否有效、成果是否可复现，均必须在**签发当时**重新验证。

## 操作要求
1. 依据 `TASK_QUEUE.json` 检索目标任务及所有直接依赖。
2. 在外部跟踪工作区保存符合 `TASK_EVENT_SCHEMA.json` 的事件；使用稳定事件 ID 和时间戳。
3. 签发时附 `DISPATCH_RECORD_TEMPLATE.json` 字段对应的真实值，并锁定任务引用的指挥包 SHA256/版本标识。
4. 交付时附 `DELIVERY_EVIDENCE_TEMPLATE.json` 字段对应的真实值，不允许留空占位并声称通过。
5. 测试和审批分别留证，签收时填写 `ACCEPTANCE_RECORD_TEMPLATE.json` 对应的真实审核结果；`NOT_TESTED` 不得按 `PASS` 计。
6. 记录受影响 `screenId`、`assetId`、接口或数据域，以便精准回归验证；旧事件不覆盖，采用追加记录。

## 上游验收撤销的影响传递
`DEFECT_REOPENED` 必须有独立审核证据，只能由协调或 QA 角色记录。原 `ACCEPTED` 失效后，所有直接或间接依赖的已签收任务标记为 `AT_RISK`，禁止继续作为其他任务签发依据；协调 Agent 在外部工作区重新复核这些依赖，不能直接将其恢复为已验收。
