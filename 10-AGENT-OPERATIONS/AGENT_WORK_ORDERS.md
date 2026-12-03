# 任务下发与首批执行顺序

协调 Agent 使用 `TASK_QUEUE.json` 为唯一待办清单，向每个 Agent 提供**任务标识 + 当前版本规范路径 + 验收条件**，不要要求从整个包中自行搜索所谓“最新”文档。

## 第一组：可以并行开展的规范工作
- `PRODUCT-CORE-001`：形成四条研发主线共同使用的现行规则基线与阻塞清单，供后续 FOUNDING / FAMILY / RUN 任务正式签收后解锁；与首批独立专业任务并行准备，不等于自动批准待定事项。
- `OPS-001`：确认外部任务跟踪位置与签发/审批责任；所有交付回写由它管理。
- `UX-001`：输出族人名册及统一人物快照的页面状态与组件契约，不制作程序成品。
- `ART-001`：GPT先形成完整页面与共享聚落母版，用户确认后登记必要拆图、复用组件与交接要求，不默认为已审批生产场景。
- `DATA-001`：细化入局事务契约、失败状态和需批准策略，未定数值保持阻塞。
- `QA-PLAN-001`：提前整理可执行验收矩阵与所需真机/构建证据，不得对尚不存在的交付物签收。
- `HISTORY-001`：进行地图与地点证据/许可**缺口核对**，未满足 `SCENE_ENTERABLE` 时输出阻塞信息，不画成正式场景。

## 第二组：需严格检查上游成果
- `VISUAL-BASELINE-001`：在 UX、ART 和 QA 计划已签收后开展跨专业视觉/交互/技术基线审批；仅参考图或文档清单不足以解锁客户端。
- `CLIENT-001`：必须核验 `VISUAL-BASELINE-001`、`DATA-001` 的真实签收记录与批准的可用基线；在独立工程仓库验证 Cocos UI。
- `QA-001`：仅在 `CLIENT-001` 有可测构建时执行实测验收，且复用 `QA-PLAN-001` 的测试计划。

## 可下发的明确说明
### PRODUCT-CORE-001
范围：首次建族、真实宗族、入局和独立人生核心不变量；逐项交付来源、允许行为、禁止行为、异常用例与待决决策。独立策划复核后才能解锁依赖它的后续设计任务；不能新增玩法或填写未定数值。

### UX-001
范围：`TARGET_PERSON_SELECTION`、`TARGET_PERSON_PREVIEW`、`RANDOM_PERSON_PREVIEW`；产出状态图、字段表、单选/不可用/快照失效与返回逻辑；只保留一份共享人物快照组件规格；不得新增属性等级、固定人口或收费规则。

### ART-001
范围：资料页与共享聚落的完整母版、确认后的必要拆分、组件及相机；单页概念图与可编辑生产资产必须标不同状态；不得引入独占宗祠或无地点准入的真实地图。

### DATA-001
范围：权威 `WorldClock`、`FamilyRevision`、合格人物、指定卡权益、入局幂等与冻结快照；产出错误码/事务测试计划；不得自行批准费用、抽样权重、离线新 Run 边界。

### QA-PLAN-001
范围：正常、空池、无权、失效、重试、串人物、弱网和设备安全区；列明每种测试需要什么可复现证据；不出 QA PASS。

### HISTORY-001
范围：地点证据、地图几何与许可的准入差距；不把来源卡直接升为可进入场景，不虚构坐标。

## 任务交接校验
逐任务交付对象和依赖签收材料见 `TASK_HANDOFF_MATRIX.md`。在确认 `CLIENT-001` 可签发之前，应在外部任务工作区取得 `VISUAL-BASELINE-001`、`DATA-001` 各自的真实 `ACCEPTED` 事件及制品哈希；此包中的任务定义不能代替这些事实。

## 联合签收的实际判定方式
`VISUAL-BASELINE-001` 不是制作一张综合海报。协调 Agent 应为 `TARGET_PERSON_SELECTION`、`TARGET_PERSON_PREVIEW`、`RANDOM_PERSON_PREVIEW`、`FAMILY_HOME` 分别收取符合 `VISUAL_BASELINE_GATE.md` 审查矩阵的成果和审核记录。任何一页的强制项未验证、素材只处于参考状态或缺少正式批准，均不得标记视觉基线为 ACCEPTED，也不得向 CLIENT-001 正式派单。

## 唯一任务定义与首批签发
首批7个READY任务的完整 objective、references、deliverables、acceptance、requiredEvidenceKinds 直接从 TASK_QUEUE.json 读取，不维护重复工单镜像。协调Agent核对实际工作区、授权身份、包SHA256及引用哈希；外部交付保留 TASK_REPORT.md、ARTIFACT_INDEX.json、EVIDENCE_INDEX.json、OPEN_ISSUES.md 与独立审核。真实签发/签收依 OPS_FIRST_WAVE_LAUNCH.md 和事件门禁，不把静态工作定义变为完成记录。

## 事务工作单的部署口径
`backend-agent` 是共享接口与可信事务的责任角色，不决定运行位置。原 `RUN-SETTLEMENT-001` 的服务端重放目标指公共核验路径的设计，不要求服务端执行全部 Run；本地终章、合法结算及隔离必须独立验证。首次建族、宗族补算与 ENTRY_CONFIRM 按 TRANSACTIONS_AND_VERIFIABILITY 执行本地权威事务；适用公共权益、可信时间或公共成绩仍独立核验。验收证据以 PRODUCTION_READINESS_MATRIX 的本地和适用公共边界为准，不以改变部署来满足旧措辞。保持原任务、依赖、验收与权限不变。
