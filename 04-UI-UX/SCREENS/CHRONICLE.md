# CHRONICLE · 宗族纪事

**数据域：** `CANONICAL_FAMILY`  
**进入条件：** 已建立真实宗族，且由 FAMILY_HOME 的合法导航进入  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
读取当前已确认 FamilyState 的宗族事件、来源及 WorldTime。区分真实宗族演化事件与已合法提交的结算增量及其来源，不将结算来源描述成真实人生历史。

## 合法交互与出口
VIEW 在本页筛选、查看已确认宗族事实，返回 FAMILY_HOME；浏览不触发补发收益或改变宗族。

## 异常及未就绪状态
无纪事显示空态；不同版本需刷新。

## 不可违反
不混入任何 Run 的模拟未来、未结算成果或未提交的宗族预测。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
