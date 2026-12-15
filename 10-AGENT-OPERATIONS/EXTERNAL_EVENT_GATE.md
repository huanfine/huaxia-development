# 外部任务事件核验门禁

本文件规范**指挥 Agent 如何核验其他 Agent 的真实工作记录**，不代表任何任务已经派发或完成。正式包不存放任务执行日志、演示代码或假验收记录。真实记录可集中在同一 Issue/PR，逐事件导出时引用原记录；无需另外建跟踪系统或逐事件重复人工登记。现有 ZIP 基线、证据文件及独立审查要求仍适用。

## 使用顺序
1. 协调 Agent 从正式发布的 ZIP 文件计算 SHA256，将其写入真实任务的签发记录；每次换包必须锁定原任务对应的发布基线。不要使用 `MANIFEST.json` 的某个单文件哈希替代 ZIP 哈希。
2. 从已授权的实际工作区（可以是 GitHub Issue/PR 及其证据附件）导出 `{"events":[...]}`，按照事件发生顺序排列；按 `TASK_EVENT_SCHEMA.json` 补齐每项记录的真实 ID、时区时间、角色、证据引用及发布基线。
3. 运行：`python3 10-AGENT-OPERATIONS/VERIFY_EXTERNAL_TASK_EVENTS.py --package-sha256 <发布ZIP的64位SHA256> --records <外部事件导出.json>`。
4. 返回 `FAIL` 时，协调 Agent 必须补齐缺失证据或退回任务；不能修改记录伪造成功。
5. `PASS` 仅证明**事件数据的结构、状态转移、签发角色、逐项 QA 证据映射、已附文件的哈希一致性、审批存在性和依赖先后**符合门禁；不证明产物可以运行或历史/玩法已获批准。这些仍需专业 Agent 实际验证。

## 事件的附加字段
除 `TASK_EVENT_SCHEMA.json` 的通用字段外：
- `DISPATCHED`：`dispatchRecordId`，以及真实 `evidenceRefs`；执行者由签发单指定。协调 Agent 自身负责的任务由 product-owner 签发及解阻。
- `SUBMITTED`：`artifactIndexRef`、交付证据引用。
- `QA_RECORDED`：`criteriaResults`，键是任务定义中**完整原文**的验收条目，值为 `PASS` / `FAIL` / `NOT_TESTED`；`criteriaEvidenceRefs` 对每条验收要求绑定非空证据 ID 数组，证据须在同任务的 `SUBMITTED` 或本次 QA 事件中出现。
- `APPROVAL_RECORDED`：`approvalId`、审批证据；ART-001 与 VISUAL-BASELINE-001 必须由 product-owner 记录并引用同任务 `product_owner_approval` 类型的实际证据，明确批准对象和版本；外部系统核验真实身份与权限。指挥包不得替代真正的业务/专业审批。
- `ACCEPTED`：`acceptanceRecordId`、签收证据；必须先具备全项 `PASS` 和相应审批，再由有权角色签收（一般任务为协调 Agent；协调 Agent 自身负责的任务为独立 QA）。

## 内置模拟演练
执行：`python3 10-AGENT-OPERATIONS/VERIFY_EXTERNAL_TASK_EVENTS.py --self-test --package-sha256 ` 后接任意用于测试的 64 位十六进制字符串。

该演练仅在进程内构造虚拟事件，验证正常签收、缺少 QA、缺少审批、未测项、提前解锁客户端任务、重复事件、角色错误、发布基线错误等情况。**不把虚拟完成记录写入 ZIP，也不将测试通过视为 Agent 已实际工作。**

## 已知严格边界
自动校验不能代替外部证据的存储有效性、签名真实性、审批权限验证、交付物哈希复核与真实 QA。对同一任务的返工、重新签发、跨发布基线变更，必须保留历史事件并由协调 Agent 按 `TASK_STATE_MACHINE.md` 复核，不能用单次模拟演练代替审查。

## 正式签收额外要求
有 `ACCEPTED` 的事件流必须一并提供外部 `evidence-register.json` 及对应证据文件根目录；不能只凭 `evidenceRefs` 文本或 Agent 自报 `PASS`。证据登记格式：`{ "evidence": [{ "evidenceId": "...", "taskId": "UX-001", "kind": "ux_contract", "path": "relative/file.ext", "sha256": "64位hex", "reviewerRole": "qa-agent" }] }`。证据文件不放入指挥 ZIP；可用独立工作区导出的本地镜像做校验。提交的 kind 必须覆盖任务定义的 `requiredEvidenceKinds`，并提供独立审核记录；验证通过后仍需专业人工检查内容真实性。

`python3 10-AGENT-OPERATIONS/VERIFY_EXTERNAL_TASK_EVENTS.py --records task-events.json --evidence-index evidence-register.json --evidence-root ./evidence --package-sha256 <发布ZIP的SHA256>`

## 防止“签发附件冒充成果”
任务 `requiredEvidenceKinds` 必须由 `SUBMITTED`、`QA_RECORDED` 或 `APPROVAL_RECORDED` 阶段引用的实际证据覆盖；仅出现在 `DISPATCHED` 中的签发附件不能满足交付证据要求。所有证据仍需独立专业审查，不允许用同一份无关文件批量证明所有验收条目。
