# 数据域与契约边界

## 身份对象
- `accountId`：账号内部标识，不作为玩家角色名公开。
- `modernOriginInput / currentSurnameInput`：当代输入的内部检索资料，不外显为家族证据。
- `historicalClanId / historicalRegionRef / evidencePathIds`：审核通过的历史氏族背景与证据引用；证据路径可为空。
- `familyId / familyDisplayName / familyOriginConfig / familyMemberIds`：真实宗族身份及合法配置。
- `personId / visualId`：真实族人身份及跨页面视觉身份；既有入局事务的 `actorId` 引用同一真实族人身份，不生成第二个族人ID，不替换现有接口字段。
- `runId / RunStartSnapshot`：独立模拟身份与冻结起点。

## WORLD
`WorldTime` 为服务可验证世界时钟；没有可信锚点不能显示假年份。地点需独立的历史性、几何、许可和可进入状态。

## CANONICAL_FAMILY
`FamilyState` 只由其合法事件及世界演化更新；当前族人的存在、亲属、居地由此域确定。Run模拟婚育/死亡/财富不得直接复制回 FamilyState。

## PRE_FAMILY
持有当代输入线索、氏族候选证据及尚未提交的建族预览；提交后才产生真实 FamilyState。

## PRE_RUN
持有真实 `actorId`（对应选中的 `personId`） 的抽取/指定结果，连接世界时间和 `FamilyRevision`。校验人物资格与权益后才可正式开局，过程可回退或失败但不得假创建 Run。

## RUN
独立的 `RunState/RunClock` 与人物起点快照；事件、NPC对话、局内关系只在 Run 内生效。合法终章经明确白名单与幂等结算跨域；尚未批准的收益字段和数额不能添加。

## 状态安全
UI 异步状态按 ROUTE_AND_STATE_CONTRACT.md；建族、入局及结算的防重复提交按权威事务契约。所有结果都需要可追踪的权限/事实来源，UI 不可凭空生成成功态。

## 可信事务与规则引擎
建族、入局和结算的权威事务、版本校验、幂等、防重放及确定性规则约束详见 `TRANSACTIONS_AND_VERIFIABILITY.md`。本地行动记录不是防作弊事实；Redis 不是唯一权威时间源；本地原子事务及公共可信事务各自的唯一约束决定对应成功态。
