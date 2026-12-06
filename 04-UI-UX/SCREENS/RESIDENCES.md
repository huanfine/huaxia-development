# RESIDENCES · 宗族居地

**数据域：** `CANONICAL_FAMILY`  
**进入条件：** 已建立真实宗族，经 FAMILY_HOME 或 WORLD_MAP 的合法导航  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
经核验真实居地、locationId、FamilyState投影。

## 合法交互与出口
VIEW_LOCATION 查看真实居地；符合地图准入时打开 WORLD_MAP；返回 FAMILY_HOME。

## 异常及未就绪状态
尚未获得地图准入但具有合法宗族居地事实的条目，只展示可知居地资料与受限原因，不生成地图定位或可进入场景。居地事实本身无效时明确提示，不以参考坐标补齐。

## 不可违反
不是领地经营；不编造经纬度。非领地经营，地图共用locationId

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
