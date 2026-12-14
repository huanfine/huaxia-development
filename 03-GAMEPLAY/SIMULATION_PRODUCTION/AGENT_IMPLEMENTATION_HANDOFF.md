# 给实现 Agent 的可执行交接（候选补充）

## 模块职责

- `HistoricalConstraintProvider`：读取带来源、时间/地域窗口及真实性状态的制度/时代事实；返回可用规则约束和不确定性，不生产故事。
- `RunSnapshotFactory`：仅依据通过资格与权益校验的族人真实快照建立 Run，防止重复扣费和跨局污染。
- `AutonomousActorScheduler`：在 RunClock 里驱动角色自主行动，必须支持暂停/恢复、局内多 NPC、确定性随机流。
- `ActionEligibility`：硬约束（时间、位置、身份、资源、知识）先于角色偏好评分；非法动作不得提交。
- `IntentAndConflictResolver`：角色基于自己的信念/目标独立响应，处理有限资源、相互冲突与 NPC 拒绝。
- `CausalLedger`：仅追加的局内因果事实、可追溯因果引用（候选语义见 STATE_AND_KNOWLEDGE_CONTRACT 中 causalRefs；直接父事件引用属于该语义，不另建日志）；为重放和恢复提供依据。
- `PlayerInterventionGate`：只把真正关键的、角色可知的冲突送到玩家操作层；不按预写章节触发。
- `NarrativeProjection`：将已提交事实映射为可读内容、对话和场景热点；生成文本无跨域写权限。
- `RunSettlementBoundary`：验证终章与白名单、幂等处理；未批准奖励阻塞。

## 分步交付与证据

1. 先做“无 UI、无 LLM、无预写剧情”的确定性模拟骨架：给定冻结快照及种子，可自动输出事实日志、人物状态和 NPC 决议。
2. 在模拟骨架上加入信息不对称、承诺、关系和资源竞争；证明变更一个真实可行条件会改变可执行动作与结果，不只改文本。
3. 加入关键事件中断与玩家命令，验证玩家准备与 NPC 反制能改变因果；无关键事件时自动推进。
4. 用正式页面契约接入庭院、NPC 放大层、抉择与终章回顾。美术先确认完整共享场景及页面母版，再拆必要资源；工程按同源母版装配，不依事件样本绘制专属背景。
5. 最后接合法的 Run 终章与跨域结算；策略未批复部分保持不可用，不私设奖励。

## 研发依赖/审批

现有 `TASK_QUEUE.json` 才是正式派单依据；本指南只是为相关合法任务定义技术验收目标，不新增任务状态。规则阈值、人物能力与经济数值未定，不得从示例数字反推生产默认值。历史资料和生活常识可用于约束行为与物件，不是剧情卡库。

## 首轮可玩性验证输入

以 `SIMULATION_PIPELINE.md` 第9节的纯虚构样板为输入，在独立 TEST_ONLY 环境中构建规则骨架；不得将样板转化为固定剧情事件。宗族成长候选见 `02-GAME-WORLD/WORLD_AND_FAMILY.md`，结算候选见 `03-GAMEPLAY/RUN_STATE_AND_SETTLEMENT.md`。输出事实日志、各角色可见投影、命令重放结果及拒绝原因；测试与生产配置物理隔离。当前不宣称已有运行引擎或已签发研发任务。

## 专项消费与交接（TEST_ONLY）
历史行为线索统一读取 `09-REFERENCES/SIMULATION_KNOWLEDGE_CONSTRAINTS/README.md`，按已有 SOC 语义验证，不增加平行知识或规则系统。人物差异、生命周期和跨局成长分别按 `RUN_ENTRY_AND_LIFECYCLE.md`、`RUN_STATE_AND_SETTLEMENT.md`、`02-GAME-WORLD/WORLD_AND_FAMILY.md` 执行。交付以同条件对照的合法动作、NPC 意愿与拒绝、可见信息、因果轨迹、资源守恒、版本及跨域事务证据为主；连续两局应提交实际体验及首页反馈记录。既有合成测试只作回归，新增专项尚待真实实现，禁止伪造签收。人物及 UI 同源复用，现有任务队列及审批不变。

## 连续因果证据（TEST_ONLY，尚未联测）
沿 SIMULATION_PIPELINE.md 与 STATE_AND_KNOWLEDGE_CONTRACT.json.decisionStages，在同一合成 Run 中记录一次真实行动提交及后续共同处境：实际学习或协作、仅获承诺、请求被拒三路，固定无关条件。每路报告初始事实与冻结版本、合法行动及实际代价、独立 NPC 回应、承诺与履约分别对应的事实、原子状态变化、合法知情范围、后续行动集合及其前因引用；对照无余量、资格失效与阶段边界保存恢复。复用 EMERGENT_QA_CASES.json 中 life_experience_changes_later_eligibility、life_stage_resume_and_open_obligation、life_cross_role_reciprocity、life_eligibility_loss_and_recovery、ui_journal_scope_and_causality；不要求单独开发这些机制或新增场景。自然终章及跨域结算按既有独立合同验证，显式测试终章不得代替自然终章证据。各项分别记录 PASS/FAIL/NOT_TESTED；孤立功能测试或静态定义覆盖不能宣称连续体验已通过。

## V3 最小连续联测顺序（TEST_ONLY，复用既有规格）
现有设计已定义人物差异、历史适用、生命周期与结算，不新增执行器、剧情、页面、正式任务或生产数值。先核对实际工程既有建族、入局、readiness、replay、checkpoint 与结算接口；缺失或被批准策略阻断时如实记录，不用单独 Python 夹具或直接拼装状态冒充贯通。统一跨模块测试配置只取 DECISIONS_PENDING 的建议原型配置并记录版本；不得混用局部结算夹具数值。终章来源、成果资格及家族账务对照的最小候选统一引用该文件 V3 终章与家族反馈节，不另造默认寿命、终章命令、类别优先级或奖励数值。产品负责人已明确批准 DECISIONS_PENDING 中 V3-TEST-LIFECYCLE-COOP-01（APPROVED_TEST_ONLY），作为当前唯一精确的隔离生命周期与合作结算输入；须在新测试存档/新 Run 冻结该策略，不追改 f2d615 中 active Run。缺合法测试入口、有效策略绑定或必要事实时仍按既有边界阻断；该批准不是生产批准、正式任务签发或验收。其年龄、合作资格和合成测试赛季语义以 DECISIONS_PENDING 同名节为准，不从其他局部夹具取值或另造默认。
| 顺序 | 最小输入及执行 | 现有用例与判据 |
|---|---|---|
| 1 人物与内容 | 同一合成乡里，复用 CONTENT_AND_ART_DELIVERY_GUIDE 的甲乙起点及已验证的请求/履约/准备语义。固定无关条件，比较两位族人；同一族人对照合法筹备与自主推进；仅换姓名立绘为负例。另以第二同类事务实例证明配置复用，不复制执行器。 | different_person_same_region、life_multirun_meaningful_difference、life_experience_changes_later_eligibility；记录合法动作、实际选择、独立回应、时间资源、后续因果；不得预定不同结局。 |
| 2 历史条件 | 复用 HS-02/03、HS-06/07 中与实际测试行为相关的一组已有合成适用条件。固定人物、规则、种子，分别比较适用、不适用、必要覆盖缺失；只改称谓为负例。按 HISTORICAL_CONTEXT_BINDING_GUIDE 分离研究来源、测试规则及角色知情。 | test_regional_context_action_difference、historical_admission_gate；合法行动或机会成本产生真实差异；未知与不适用分别处理；所有历史样本保持未准入，不强制实现新职业或历史制度。 |
| 3 合法连续入局 | 在隔离模拟家族替身内通过已有建族事务、候选名单绑定及合法入局冻结真实起点；至少两个 Run 的起点来自合法入局链而非直接构造已入局成功态。 | 既有 ENTRY_STATE_ACCEPTANCE_MATRIX 的版本、名单、幂等、资格及 RUN_ENTRY_AND_LIFECYCLE；记录 FamilyRevision、worldAnchor、entryTxnId、runId 与实际冻结输入。缺接口记 NOT_TESTED，缺审批记阻塞。 |
| 4 人生延续与终章 | 使用同一 Run 的事实链执行事务、自主推进与阶段条件变化，保存恢复；保持历史事实、义务和时钟连续。自然终章须按获准规则与合法事实，readiness READY 不是终章；显式测试终章仅在既有合法隔离测试入口和冻结策略具备时执行。 | life_stage_resume_and_open_obligation、resume_integrity、same_seed_replay；自然终章和测试终章分别报告；未有合法终章路径不得直接设置 ended、注入成功结算或借达到步数冒充自然终章。 |
| 5 家族反馈与再次入局 | 仅合法测试终章进入既有本地结算路径。固定测试成果事实，核验批准测试白名单、幂等与当前家族版本；对照白名单未批准、重复提交/资格与当前宗族已推进。按 growth_retry 销毁原服务及存储适配器、只从实际隔离持久存储恢复；分别记录提交前失败、写后响应丢失、冷重建后原收据、当前家族版本/余额/资格及 Run 占用状态。不得用原 Map、内存对象或 fixture 重新注入已提交结果冒充耐久恢复。返回同一家族，从当前合法名单开启第二 Run，测试支持仅在已有明确策略及真实消费接口存在时对照。 | settlement_block、growth_retry、growth_repeat_qualification、family_run_snapshot_isolation、family_next_entry_support_counterfactual；不回写模拟未来，不写公共榜单；第二局观察实际可行条件，不保证奖励或成功。 |
不要求一次执行全部78个候选用例；按上述真实路径提交逐项证据映射。规则内核连续闭环、客户端连续体验、真机/公共事务、自然终章及正式结算分别评价，不能以某一层 PASS 覆盖其他层。V1 引擎阻塞不妨碍无依赖的共享内核或隔离事务验证；没有实际客户端记录不得宣称玩家体验闭环或 V4 空间输入完成。

## 实现复杂度约束
上述九项名称为逻辑职责，不要求九个类、服务、数据库、任务或独立系统。初期在一个可测试的纯规则核心内复用现有状态、事务与事件记录即可。玩家与NPC使用同源合法性检查及状态提交；成长、情感回顾、并行事务和历史适用性仅消费已有事实及获批状态，不因候选机制新建平行引擎或生产字段。只有最小因果切片暴露实际不能复用的职责且通过变更审批，才拆分实现。

## 历史适用性的独立判断（TEST_ONLY 交接）
沿既有 HistoricalConstraintProvider 与 ActionEligibility：每个候选规则单独消费冻结的 historyVersion、rulesVersion、RunClock、locationId、角色身份及对应证据准入状态；不得以整局一个历史适用布尔值替代逐规则判断。研究条目、缺失范围及不匹配条件均不激活该具体历史规则；其他具备独立有效依据的候选行动仍按既有合法性检查。制度适用边界前后分别重验请求、回应及实际履行，已提交事实不倒改；未履行承诺按既有获批过渡规则处理，缺规则时阻塞依赖处理而非擅自认定违约或取消。局内时钟使用冻结历史版本；客观限制与人物知情分别更新。沿 historical_transition_pending_obligations、historical_admission_gate 等既有用例提交实际引擎证据。长期夹具内的抽象时间、地点和身份仅验证隔离语义，不是正式历史数据或引擎验收，不增任务及生产字段。

同一合成机会恢复夹具的后续对照：以实际完成学习的事实作为抽象协作资格的必要依据；接受学习请求、物资交付本身、显示经验文字均不等于学习完成。新机会仍需要真实可用、角色已知、当前接触与容量成立；请求、独立回应、实际执行分别留事实及前因引用，临时条件失效不得抹除已发生学习，也不得自动履行承诺。此抽象协作仅为 life_experience_changes_later_eligibility 与 life_eligibility_loss_and_recovery 的合成候选验证，不是历史制度、正式职业资格、自动关键抉择或实际引擎实现。

自主目标排序对照继续复用同一机会恢复夹具与合法行动集合：先核验硬条件，再以已知生活缺口、持续偏好、实际机会及已有承诺产生下一合法意图。对照相同合法行动集合下的资源压力与持续偏好差异、请求被拒后的回退、承诺暂时不可履行及条件恢复；记录选择理由，保留已提交事实与当前合法行动集合。测试中的生计优先序仅为隔离替身，不代表游戏人物一律优先谋生或正式性格权重；不批准目标期限、违约、阶段或关键抉择阈值。实际实现仍按已有关键节点门禁处理，不以自主排序替代玩家合法介入。

V3 入局事务证据补充：冻结记录不等于持久 Run 创建。通过合法建族与名单核验取得冻结人物实际经历、家庭责任、资源与已知条件，映射既有模拟语义并对照合法行动差异；原子持久化 Run、冻结身份和提交收据，测试相同请求重试、提交失败恢复、checkpoint 身份一致及不同请求被 CURRENT_RUN_EXISTS 阻止。不得删除冻结记录或伪造终章绕过防护。无现有合法接口或策略时如实记录阻塞，不自行批准生产 schema、奖励或生命周期规则。
