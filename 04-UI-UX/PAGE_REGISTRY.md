# 页面注册表阅读说明

唯一机器可读路由见 `PAGE_REGISTRY.json`（24 个独立页面 + 1 个非渲染核验节点）。页面名称及任务卡链接见 [页面任务卡目录](PAGE_CARDS.md)。不再维护第二份手工路由表。

`ENTRY_CONFIRM` 只在 `flowNodes` 中声明。路由不能用视觉稿或旧示例覆盖；回退、导航深链由已批准产品契约和运行时权限控制。

## 工程导航约束
注册表的 `next` 是主流程，`navigationTargets` 为受权限约束的辅助导航；它们不能合并成“任意跳转”。人物档案采用 `CALLER_RETURN`，详细规则见 `ROUTE_AND_STATE_CONTRACT.md`。
