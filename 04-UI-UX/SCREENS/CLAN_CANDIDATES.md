# CLAN_CANDIDATES · 寻踪溯源

**数据域：** `PRE_FAMILY`  
**进入条件：** MODERN_CLUES  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
经审核氏族候选、证据路径、时序、争议。

## 合法交互与出口
REVIEW_EVIDENCE 在本页查看来源及争议；CHOOSE 仅在所选氏族获可玩审核后进入 FAMILY_PREVIEW；BROWSE -> CLAN_LIBRARY。

## 异常及未就绪状态
无可信候选仍可自选；争议须标明；审核失败不推荐。

## 不可违反
不使用虚构匹配分、迁徙路径或血缘断言。无可靠候选仍可进氏族库；无血缘概率

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
