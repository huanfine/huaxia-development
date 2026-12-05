# 总指挥 Agent 派单判定（统一执行候选）

本文件为操作判定方法，不创建新任务状态、不替代 `TASK_STATE_MACHINE.md`、`PRODUCTION_RELEASE_RULES.md` 或外部事件记录。按 `DISPATCH_GATE_MATRIX.json` 判定任务所处阶段。**QA 规划任务不得因尚无目标设备测试证据而被拦截。**

## 第一步：锁定签发对象
1. 读取 `00-START-HERE/START.md`，核对权威包 SHA256 或文件版本及变更批准记录。
2. 在 `TASK_QUEUE.json` 确认唯一 `taskId`、`ownerRole`、`dependsOn`、`references`、`deliverables`、`acceptance`、`requiredEvidenceKinds`、`evidenceAcceptanceScope`。
3. `READY` 仅代表静态可评估；`BLOCKED` 和无依赖任务一样必须检查 OPS 权限、真实工作区、待决规则和外部事件。`OPS-001` 必须先确认执行环境与签收权限；可并行**评估**其余首批六项，不能提前假定已实际签发。
4. 检查相关上游 `ACCEPTED` 外部有效记录、制品可访问性、哈希和失效/重开情况。没有外部事件不能以包内静态信息冒充签收。

## 第二步：按阶段执行适用门禁
- **DESIGN_REVIEW**：只核任务/责任/输入/审批边界/计划类验收。不要求真机证据、四域全部 QA 签收或最终生产视觉母版。未决规则应标注为待决，不得替代产品裁决。
- **PRODUCTION_READY**：按**任务涉及的工作域**检查已批准的业务/数据/视觉/史地约束、直接依赖的有效签收、独立 QA 计划与工程环境；其他不相关领域的 QA 不是统一前置。生产准入只允许正式工程派单，不代表已实现。
- **RUNTIME_ACCEPTED**：由独立 QA 对真实目标环境制品、构建/设备信息、可复现步骤、日志、截图或视频、性能及适用契约逐条核对；`NOT_TESTED` 不可视为 `PASS`。

## 第三步：Skills 与交付
- Skill 路由遵循 `SKILL_ROUTING_POLICY.md` 和 `SKILL_ROUTING_REGISTRY.json`；候选 Skill 默认禁用，不能自动安装、越权修改规则或代替签收。
- 签发单必须锁定任务规范与哈希、外部成果位置、唯一执行角色、审核负责人、必需证据、适用阶段和阻塞原因；经授权在外部系统发出真实 `DISPATCHED` 事件，包内不保存假事件。
- 提交后收取任务报告、制品/证据索引、开放问题；QA 独立审核。未过检按现行 `CHANGES_REQUESTED` / 阻塞流程处理，已签收上游被重开时向下游传播 `AT_RISK`。

## 决策出口
- `ELIGIBLE_FOR_DISPATCH_REVIEW`：只能进入真实签发权限核验，不是已派发。
- `WAIT_UPSTREAM_ACCEPTANCE`：依赖的有效真实签收不存在或已失效。
- `WAIT_PRODUCT_DECISION`：产品规则未批准；可另报隔离的规划/TEST_ONLY 方案，但不得扩大现有任务范围。
- `WAIT_DOMAIN_PRODUCTION_GATE`：涉及领域的生产前门禁不足。
- `WAIT_RUNTIME_EVIDENCE`：不能将设计/静态测试称作运行验收。
- `ESCALATE_SPEC_CONFLICT`：原规范冲突，由 `CHANGE_CONTROL.md` 处理。

以上出口属于**决策标签而非现有任务状态**，不得写入 `TASK_QUEUE.json.status` 或伪装成 `TASK_EVENT_SCHEMA.json` 中的新事件类型。

## 执行前后对照（整改候选）
在原签发模板补充实际输入、执行能力、允许变更范围与不变量、验收方法；缺失必需输入时使用既有 WAIT_UPSTREAM_ACCEPTANCE / WAIT_DOMAIN_PRODUCTION_GATE，冲突使用 ESCALATE_SPEC_CONFLICT。对不依赖缺失项的设计/TEST_ONLY工作仍可按适用阶段评估，不得以生产门禁阻塞全部研究。签发之后按 DELIVERY_PROTOCOL 比较实际输入和差异，连续关键失败停止原方法并复验，不新增决策出口或正式状态。
