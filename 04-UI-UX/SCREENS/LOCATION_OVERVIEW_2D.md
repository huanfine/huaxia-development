# LOCATION_OVERVIEW_2D · 地点观察

**数据域：** `RUN`  
**进入条件：** 有效 Run 经 SITUATION_2D 的合法导航，且当前地点符合场景准入  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
合法locationId、场景模板、人物/物件投影。作为 SITUATION_2D 的可选地点信息浏览入口，不是第二个生活主界面或入局后的必经步骤；复用同一授权 SceneInstance、场景源和可见状态，不另行初始化人物、事务或模拟时钟。返回或进入合法对话时按当前状态重新核验目标。

## 合法交互与出口
OBSERVE 查看当前合法地点及可见信息；INTERACT 进入合法 SITUATION_2D 或 DIALOGUE_2D。仅导航不提交行动。

## 异常及未就绪状态
SCENE_ENTERABLE缺失不可伪装进入。

## 不可违反
完整场景母版；地图与场景 locationId 一致；历史地点准入

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。

## 场景与起点守卫
- 页面仅能在有效 Run 上下文及合法 `locationId` 下进入，不得将“游戏启动入口”视为合法入口。
- 与相同地点的 `SITUATION_2D`/`DIALOGUE_2D` 共享相同 SceneTemplate 与 cameraProfile。
- 未取得 `SCENE_ENTERABLE` 时不得将通用乡里背景标成真实可进入地点。
