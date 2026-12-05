# BRANCHES · 宗族支系

**数据域：** `CANONICAL_FAMILY`  
**进入条件：** 已建立真实宗族，且由 FAMILY_HOME 的合法导航进入  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
读取当前已确认 FamilyState 的真实支系ID、对应成员ID、形成时间及来源；支系分类由已批准的宗族规则决定，不由美术生成。

## 合法交互与出口
VIEW 在本页只读浏览支系及成员，返回 FAMILY_HOME；不新增分家、任命或支系经营操作。

## 异常及未就绪状态
无支系时明确空状态；数据版本失效应刷新。

## 不可违反
不固定长房、次房、支系数量或成员分布；未形成支系则展示空态，不因版式补造。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
