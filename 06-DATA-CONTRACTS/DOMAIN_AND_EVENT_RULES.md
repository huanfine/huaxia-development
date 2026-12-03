# 数据域、事实与因果事件协议

## 数据域
`WORLD`：服务端可信世界时间、史料发布版本和历史地点准入。
`CANONICAL_FAMILY`：familyId、familyRevision、真实成员关系、居地、事件、合法跨域入账。
`PRE_FAMILY`：当代输入线索、候选证据、玩家选定史族和尚未提交的家族生成预览。
`PRE_RUN`：选定真实族人、资格版本、指定权益、预览与入局事务。
`RUN`：冻结的入局快照、独立人物状态、NPC认知、行动、局内时间、因果事件。

## 不可违反的不变量
- UI 数据字段不能从环境图片或历史虚构推断；角色信息和按钮授权来自显式运行时绑定。
- `familyId`、`historicalClanId`、`familyDisplayName`、`personId`、`visualId`、`locationId` 和 `runId` 不得互相替代。
- 历史事实有 sourceId 与审查状态；现代线索不映射成已证实血统。
- `RunEvent` 不能直接覆盖 FamilyMember 或 FamilyChronicle，只有明确获批白名单通过结算事务跨域。

## 运行时验证
消息和持久化均附 schemaVersion、rulesVersion、relevantRevision；仅合法字段可写入。拒绝过期 FamilyRevision、错误人物资格、重复命令、无来源结果、非法时间/地点和未经授权的客户端输入。

## 幂等及事务
正式立族、合法入局、终章结算须使用带请求指纹的幂等键和持久化唯一约束；数据库事务是最终安全边界。Redis 锁只能优化竞争，不能作为合法性唯一来源。
