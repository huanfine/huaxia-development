# CLAN_LIBRARY · 择族立世

**数据域：** `PRE_FAMILY`  
**进入条件：** CLAN_CANDIDATES, FAMILY_PREVIEW, MODERN_CLUES  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
historicalClanId、时代有效地理、证据审查及可玩资格。

## 合法交互与出口
SEARCH 在本页搜索及筛选，READ 在本页查阅资料；仅 CHOOSE 已获可玩审核的氏族才进入 FAMILY_PREVIEW。

## 异常及未就绪状态
搜索无结果可重试；未获可玩资格不得提交。

## 不可违反
动态可滚动名录，不把静态图当数据。无可玩审核不能确认

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
