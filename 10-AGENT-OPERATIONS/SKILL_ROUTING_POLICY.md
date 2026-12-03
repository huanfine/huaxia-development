# Agent Skills 按需路由与权限控制（指挥层增补候选）

## 定位与优先级
Skill 是执行方法，不是游戏事实、产品裁决、源码库或新的指挥入口。权威顺序为 `00-START-HERE/START.md`、已批准的现行领域契约、任务签发单、经审核启用的 Skill；冲突立即回报协调 Agent，走 `CHANGE_CONTROL.md`，**不得使用 Skill 覆盖现行契约**。本文件仅用于候选集成，不构成任何 Skill 获准运行或安装。

## 加载步骤
1. 协调 Agent 按 `TASK_QUEUE.json` 唯一 taskId 查 ownerRole、dependsOn、references、requiredEvidenceKinds 与 evidenceAcceptanceScope，验证外部签发先决条件。
2. 仅按 `SKILL_ROUTING_REGISTRY.json` 为当前任务装载必要的 Skill 条目；在真正下载/安装前审核来源、许可、版本、脚本执行权限、外部调用与网络访问。未批准的候选 Skill 保持禁用。
3. 执行 Agent 优先读取任务单中的 references；Skill 只能建议做法和检查项，不能自造具体年份、结算、概率、地点、视觉母版或已完成证据。
4. Skill 生成的每项成果必须落入**外部成果仓库**，引用 taskId、源规范路径、对应提交 SHA256/版本和测试证据；不得直接写入指挥包。
5. QA 以任务原有 acceptance 和门禁独立审核。Skill 自测 PASS 不能替代目标环境真实验收。

## 最小权限原则
- 规划/UX/史料任务默认不需要 shell/network 写权限；能只读便只读。
- 美术候选允许产生单独资源，但不得自动将 `REFERENCE_ONLY` 升级为正式资产。
- 客户端/后端 Skill 仅允许对已签发的外部工程工作区进行更改；对指挥包写入需正式变更批准。
- 不接受来源不明、许可不明确或请求读取私密凭据的第三方 Skill；不得自动运行第三方提供的安装脚本。

## 冲突与回退
Skill 与现行规则冲突时暂停该 Skill，记录 `taskId / skillId / referencedRule / conflict / proposedResolution`；原任务保持当前有效状态，必要时依既有协议登记 `BLOCKED_DECISION`。禁用或撤回 Skill 不影响既有验收事件的不可变审计，但要复核受影响产物。
