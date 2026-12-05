# GENEALOGY · 族谱

**数据域：** `CANONICAL_FAMILY`  
**进入条件：** 已建立真实宗族，且由 FAMILY_HOME 的合法导航进入  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
只读投影当前已确认 FamilyState 的 personId、亲属关系事实及其世界时间；成员节点及连线来自真实宗族事件，不能用图形布局推断关系。

## 合法交互与出口
VIEW 浏览族谱、聚焦真实成员；按注册表打开合法 PERSON_PROFILE 或返回 FAMILY_HOME，不创建人物或 Run。

## 异常及未就绪状态
空族谱或关系未核实时不补造连线。

## 不可违反
不固定世代、人数或亲属连线；不将 Run 的婚育、死亡等模拟事实并入族谱。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
