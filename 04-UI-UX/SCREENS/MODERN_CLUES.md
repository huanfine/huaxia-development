# MODERN_CLUES · 寻根问族

**数据域：** `PRE_FAMILY`  
**进入条件：** ERA_INTRO  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
当前籍贯、现用姓氏（均选填），仅作为历史氏族检索线索；不是家族展示名称，也不是现实祖源证明。

## 合法交互与出口
VIEW_CLUES 使用已填写线索进入 CLAN_CANDIDATES；SKIP 直接进入 CLAN_LIBRARY，自主选择历史氏族。填写线索不等于选择氏族或建立宗族。

## 异常及未就绪状态
空值允许自选；输入校验失败提示。

## 不可违反
不强制填写，不把当代地域当古代郡望，不作血缘鉴定或生成虚构匹配概率。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
