# 四域研发阶段视图（指挥层静态基线）

本视图只显示**应如何判断**，不推断已开发进度。当前 17 项正式任务只有静态 READY/BLOCKED，尚无从本包核实的外部签收证据。

| 工作域 | 设计合同 | 专项 QA 规划候选 | 生产候选 | 集成/运行验收 | 当前证据判断 |
|---|---|---|---|---|---|
| 首次建族 | PRODUCT-CORE-001 / FOUNDING-UX-001 / FOUNDING-DATA-001 | `FOUNDING-QA-PLAN-P` | `FOUNDING-BACKEND-P`, `FOUNDING-CLIENT-P` | 跨域集成 → 独立运行 QA | 未提供外部执行/签收证明 |
| 真实宗族 | FAMILY-STATE-001 / FAMILY-UX-001 | `FAMILY-QA-PLAN-P` | `FAMILY-BACKEND-P`, `FAMILY-CLIENT-P` | 跨域集成 → 独立运行 QA | 未提供外部执行/签收证明 |
| 入局 | UX-001 / DATA-001 / QA-PLAN-001 | `QA-PLAN-001`（现有仅入局范围） | `ENTRY-BACKEND-P`, `ENTRY-CLIENT-P` | 跨域集成 → 独立运行 QA | 未提供外部执行/签收证明 |
| 独立人生 | RUN-RULES-001 / RUN-UX-001 / RUN-SETTLEMENT-001 | `RUN-QA-PLAN-P` | `RUN-BACKEND-P`, `RUN-CLIENT-P` | 跨域集成 → 独立运行 QA | 未提供外部执行/签收证明 |

## 横向资源与发布路径

`ART-001`、`VISUAL-BASELINE-001` → `SHARED-ASSETS-P`（适用范围）；`HISTORY-001` → `HISTORICAL-RELEASE-P`（适用地点）；四域形成可测构建 → `INTEGRATION-EXEC-P` → `PLATFORM-QA-P`。

## 总指挥的阶段判定规则

1. **DESIGN_REVIEW：** 上游规范、角色、设计交付和独立设计审查成立，不要求真机结果。
2. **PRODUCTION_READY：** 适用产品、视觉、史料、数据和 QA 计划已批准，且生产任务已正式纳入队列并可签发。
3. **RUNTIME_ACCEPTED：** 实物制品在目标环境被复现，独立 QA 提交证据并完成协调签收；不得用静态文件替代。
4. **HOLD：** 缺失的条件只阻塞受影响任务，其他独立设计任务保持并行可能。

## 外部推进数据字段建议（不在指挥包伪造执行状态）

`taskId / domain / assignedAgent / externalDispatchId / upstreamAcceptanceRefs / gate / blockers / artifactRefs / reviewer / QAResult / acceptanceEventId / updatedAt`。以上字段仅为外部工作台建议，不是新增状态机。

## 候选任务启动与完成语义（不得自动签发）

- 四个 `*-CLIENT-P` 候选：上游设计获签收、适用生产门禁满足，且后端提交**获签收、带版本的接口基线**后，可提请客户端开发启动；后端完成不是派单前提。
- 四个客户端候选的最终运行验收：仍需双方真实可测制品、集成测试和独立 QA；不得以签收接口基线冒充实现完成。
- `PLATFORM-QA-P`：启动属 `PRODUCTION_READY`，需要可测集成构建；`RUNTIME_ACCEPTED` 仅作为实际 QA 与协调签收完成后的结果。
- 此处只是候选工作单的语义校正，不修改现有 17 个正式任务，也不表明后端接口、集成构建或 QA 已真实签收。
