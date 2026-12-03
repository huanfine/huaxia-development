# Agent 任务签发、交接与签收协议

## 任务源与工作跟踪
`TASK_QUEUE.json` 是**待办任务定义**，不是实际任务完成记录。指挥包中不得以静态 `READY` 误称任务已派发，亦不得因为文档生成而自动写 `ACCEPTED`。实际签发、执行、返工和签收应在项目管理员指定的外部任务跟踪工作区记录；其具体位置由 `OPS-001` 提交确定。

## 开工门禁
协调 Agent 每次发单必须执行：
1. 读取任务定义和 `dependsOn`；逐项检查上游是否有**可访问、已核验的交付物**与签收证据。
2. 检查 `references` 仍指向本包中的现行规范；如有冲突，不得由执行 Agent 私自裁决。
3. 确认 `inputs` 的真实位置、版本/校验值、使用许可、验收人及执行目标仓库。
4. 检查 `00-START-HERE/DECISIONS_PENDING.md`。如任务的核心交付依赖未定案规则，只派发非越权的骨架任务，正式功能维持 `BLOCKED_DECISION`。
5. 形成唯一任务签发记录，使用 `TASK_TEMPLATE.md` 的字段；本包 `READY` 不等于签发完成。

## 交付协议
执行 Agent 应在**指挥包之外**提交如下结构；不要把占位路径当作已存在的目录：
- `TASK_REPORT.md`：实际范围、已实现内容、未实现内容、规则偏离、风险、复现方式。
- `ARTIFACT_INDEX.json`：各交付物的相对路径、类型、版本、SHA256 与来源任务 ID。
- `EVIDENCE_INDEX.json`：测试命令、构建与环境、截图/录屏、结果、失败和限制。
- `OPEN_ISSUES.md`：阻塞、缺陷和待批准决策；无问题时可明确写无。

不得仅凭空白示意图、编译成功、生成的 Markdown 或静态检查通过宣布游戏功能验收。任何人物、场景、地点、数值的真实归属与状态需提供绑定或审批证据。

## 签收流程
- 执行 Agent：提交交付报告与证据，申请 `REVIEW`，不得自批。
- QA Agent：核对场景/功能门禁，记录 `PASS/FAIL/NOT_TESTED`，不得用缺失测试的 PASS 代替验证。
- 对应专业审核角色：如史料、策划、美术等，审核本领域事实或美术批准条件。
- 协调 Agent：核对以上记录，对合格交付更新外部跟踪状态为 `ACCEPTED`，并解锁直接依赖任务。

## 退回与重试
- 任一必要证据缺失：`CHANGES_REQUESTED`，列出明确缺项，不允许假定通过。
- 因未批准玩法、历史地点或权益受阻：`BLOCKED_DECISION` / `BLOCKED_EVIDENCE`；仅可继续与决策无关的工作。
- 对已经签收的交付发现契约缺陷时，不直接覆写既有证据；创建关联修复任务，注明受影响的依赖、页面和资产，再重新执行相应验收。

## 并行协作边界
策划与史料可并行研究，UX/美术/后端可以在已定边界内并行；客户端集成必须取得上游可用接口、UI 行为契约及资源交付。QA 可以**提前**制定测试计划，但实际验收必须等到对应可测试制品存在。

## 统一的机器可读记录
- 签发：依据 `DISPATCH_RECORD_TEMPLATE.json` 在外部工作区创建真实签发记录。
- 提交：依据 `DELIVERY_EVIDENCE_TEMPLATE.json` 按制品逐项登记校验值与测试证据。
- 签收：依据 `ACCEPTANCE_RECORD_TEMPLATE.json` 记录每项 `PASS/FAIL/NOT_TESTED`，并由协调 Agent 留下签收事件。
- 所有状态流转必须符合 `TASK_STATE_MACHINE.md` 和 `TASK_EVENT_SCHEMA.json`；`TASK_QUEUE.json` 的 READY/BLOCKED 只表达静态任务定义，不能用于证明派单和验收。

## 强制质量签收判据（任务类型适用）
每份任务的验收报告必须列明 `criteriaResults`，并将每条条件映射到可访问、校验值可比对的 `EVIDENCE_INDEX.json`/制品记录。
- **规则与架构：** 对照现行 `screenId`、数据域、已批准技术基线，提供接口/状态/风险及测试方案证据；不允许靠文件篇数签收。
- **美术与 UX：** 交付可追踪的视觉基准、组件/动态数据拆分、镜头与身份连续性；概念图只能获概念评审，不等于生产资产或运行视觉 PASS。
- **客户端/场景：** 提供实际 Cocos 编辑器/构建版本、可运行制品、目标设备和平台标识、关键路径录屏/截图、交互与异常状态、性能实测；缺少目标环境证据时实际运行项标 `NOT_TESTED`。
- **后端/规则引擎：** 提供真实事务与重试/幂等/跨域隔离验证；仅接口文本或模拟服务不等于运行 PASS。
- **QA：** 使用独立复核；每项记录 PASS/FAIL/NOT_TESTED、运行环境、制品标识、复现步骤与证据引用，未测不能当作通过。
- **历史地点：** 须提供史料、地图几何、使用许可及场景准入分别成立的证据；未准入不得签收正式地点资产。
所有正式成果若涉及批准的最终视觉效果，应有专业美术审核与实际运行截图/录屏的双重证据；允许可审核的差异清单，不允许“100%还原”或未实测性能数字作为自证。对于任务性质不适用的运行证据应标 `NOT_APPLICABLE` 并由审核方给出理由，不得用此规避真正必须测试的场景。
任何验收失败必须注明影响 `screenId`/`assetId`/契约、责任 Agent、返工任务和复验项；未经批准的降级应按 `CHANGE_CONTROL.md` 走变更审批。

## 逐项证据映射与交付阶段限定（强制）
- `QA_RECORDED.criteriaEvidenceRefs` 必须为**每条 `TASK_QUEUE.acceptance` 原文**建立一组非空证据 ID；这些 ID 必须在**该任务的 `SUBMITTED` 或当前 `QA_RECORDED`** 事件中出现，不能仅引用签发阶段材料。`criteriaResults` 的 `PASS` 不代表自动检查器替代专业判断。
- `requiredEvidenceKinds` 只能使用在该任务的 **`SUBMITTED`、`QA_RECORDED` 或 `APPROVAL_RECORDED`** 阶段附上的有效证据计入覆盖；签发单、前置说明或任务委托资料不能充当已交付成果。
- 结构及哈希校验只能验证证据**存在并被关联**，不能证明证据内容满足验收条款。专业审核必须实际打开制品并按每条条件检查，签收意见与责任者在外部工作区保留。
- 任务 `ACCEPTED` 的签收范围严格遵守 `evidenceAcceptanceScope`；仅完成设计审核不能声明 Cocos 运行、性能或真机体验已经通过。

## 证据文件真实性与结果边界（强制）
每个任务在 `TASK_QUEUE.json.requiredEvidenceKinds` 中明确签收所需证据类别。`evidenceAcceptanceScope=DESIGN_REVIEW_ONLY` 表示只验收设计/契约工作，**绝不因此解锁已实现或已运行的功能结论**；`RUNTIME_VERIFICATION_REQUIRED` 则要求目标工程的实际构建、目标环境截图/录屏、操作与设备测量等类型齐全。

外部跟踪系统导出事件时，必须同时导出 `evidence-register.json` 与对应的**可访问证据文件**。使用 `VERIFY_EXTERNAL_TASK_EVENTS.py --records ... --evidence-index ... --evidence-root ... --package-sha256 ...` 执行本地完整性门禁。每份证据需绑定 taskId、kind、文件路径、SHA256 和独立审核角色；仅含自述的 URL、空文件或散列不匹配的记录不得作为 ACCEPTED 证据。

**边界：** 文件哈希与记录结构通过仍不足以证明录屏来自真机、审核人真实或功能符合视觉要求。对应 QA/美术/技术审核必须查看源文件、运行环境与可复现过程并记录实际结论。缺少任何适用类型或任一验收项 FAIL/NOT_TESTED 时拒绝签收。已签收依赖后续被 `DEFECT_REOPENED` 时，全部依赖链下游自动视为 `AT_RISK`，需重新核验依赖，不得继续签发更下游任务。

## 内容扩展的交接证据
涉及新增人物、地域、事务或场景的交付，按 `00-START-HERE/CONTENT_AND_ART_DELIVERY_GUIDE.md` 在现有 TASK_REPORT、ARTIFACT_INDEX、EVIDENCE_INDEX 与 OPEN_ISSUES 中标识复用的正式契约和 ID、来源与许可、数据/资产差异、正反例及运行版本。复用既有机制的交付须明确是否改动执行逻辑；确有缺口时单独申请变更，不以内容制作任务暗增系统、页面或服务。未批准历史事实、规则、母版、资产各自维持原准入状态；任何一项签收不得替代其他门禁。无需新增交付目录、索引类型或审批状态。
