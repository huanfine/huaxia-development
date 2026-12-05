# 任务下发与首批执行顺序

协调 Agent 使用 `TASK_QUEUE.json` 为唯一待办清单，向每个 Agent 提供**任务标识 + 当前版本规范路径 + 验收条件**，不要要求从整个包中自行搜索所谓“最新”文档。

## 执行次序
首批 READY 任务仅在实际输入、授权、环境和适用门禁满足后并行签发；后续任务依 TASK_QUEUE.json 的 dependsOn 及真实外部签收，不从本文推定自动解锁。每张任务单直接读取该任务的 objective、screenIds、references、deliverables、acceptance 与 requiredEvidenceKinds，不复制另一套工单正文。代表页与四页正式视觉签收范围按 VISUAL_BASELINE_GATE.md。

## 任务交接校验
逐任务交付对象和依赖签收材料见 `TASK_HANDOFF_MATRIX.md`。在确认 `CLIENT-001` 可签发之前，应在外部任务工作区取得 `VISUAL-BASELINE-001`、`DATA-001` 各自的真实 `ACCEPTED` 事件及制品哈希；此包中的任务定义不能代替这些事实。

## 联合签收的实际判定方式
`VISUAL-BASELINE-001` 不是制作一张综合海报。协调 Agent 应为 `TARGET_PERSON_SELECTION`、`TARGET_PERSON_PREVIEW`、`RANDOM_PERSON_PREVIEW`、`FAMILY_HOME` 分别收取符合 `VISUAL_BASELINE_GATE.md` 审查矩阵的成果和审核记录。任何一页的强制项未验证、素材只处于参考状态或缺少正式批准，均不得标记视觉基线为 ACCEPTED，也不得向 CLIENT-001 正式派单。

## 唯一任务定义与首批签发
首批7个READY任务的完整 objective、references、deliverables、acceptance、requiredEvidenceKinds 直接从 TASK_QUEUE.json 读取，不维护重复工单镜像。协调Agent核对实际工作区、授权身份、包SHA256及引用哈希；外部交付保留 TASK_REPORT.md、ARTIFACT_INDEX.json、EVIDENCE_INDEX.json、OPEN_ISSUES.md 与独立审核。真实签发/签收依 OPS_FIRST_WAVE_LAUNCH.md 和事件门禁，不把静态工作定义变为完成记录。

## 事务工作单的部署口径
`backend-agent` 是共享接口与可信事务的责任角色，不决定运行位置。`RUN-SETTLEMENT-001` 的重放与结算按本地执行及适用公共核验分离；本地终章、合法结算及隔离必须独立验证。首次建族、宗族补算与 ENTRY_CONFIRM 按 TRANSACTIONS_AND_VERIFIABILITY 执行本地权威事务；适用公共权益、可信时间或公共成绩仍独立核验。验收证据以 PRODUCTION_READINESS_MATRIX 的本地和适用公共边界为准，不以改变部署来满足旧措辞。保持原任务、依赖、验收与权限不变。
