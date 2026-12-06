# WORLD_MAP · 历史地图

**数据域：** `WORLD`  
**进入条件：** RESIDENCES  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
可信 WorldTime、历史地点Id、时代有效几何、MAP_ANCHORED审批。

## 合法交互与出口
VIEW_VERIFIED_LOCATION：只读查阅已准入地图点；返回 RESIDENCES。SCENE_ENTERABLE 是场景资源准入条件，不是从世界地图直接进入 Run 的路由授权。

## 异常及未就绪状态
仅有证据卡不能作为定位点；地图缺失有降级。

## 不可违反
不使用假坐标或未经许可底图。未准入历史地点阻塞正式绘制

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。

## 正俯视地图与独立 UI（当前画面执行约束）
世界地图与区域/县城级地图依合法 `locationId` 保持正俯视二维位置体系，采用地形/路网/水系/地块的分块与缩放层级。纯底图不得包含地名牌、世界时间、返回/设置、底部导航或虚构示例数值。地点图标及名称独立绑定史料准入状态；未获地图准入的地点不得出现在正式地图的定位标记或可点击热点中，`REFERENCE_ONLY` 仅限隔离审阅资料，不作为运行地图图层；相同 HUD 必须复用 `VISUAL_SYSTEM.md` 规定的源组件。

## 地理数据生产阻塞
正式地图必须通过 `09-REFERENCES/HISTORICAL_MAP/ADMISSION_RULES.md`。当前可做来源卡及交互骨架，不可将豫州或颍川样本视为已审批的地图位置。

## 地理底座与逐级地图准入
参照 `09-REFERENCES/HISTORICAL_MAP/WORLD_GEOGRAPHY_FOUNDATION_CONTRACT.md`。地图底图与 HUD 独立；坐标、瓦片和游戏场景坐标须明确转换；现代自然地理只作参考，禁止把未核历史河道与州郡边界画成事实。
