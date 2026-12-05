# ERA_INTRO · 时代开篇

**数据域：** `BRAND`  
**进入条件：** SPLASH  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
展示已批准的汉魏时代叙事文案与开篇视觉；作用是交代历史背景，不预设玩家家族或人物身份。

## 合法交互与出口
CONTINUE -> MODERN_CLUES。

## 异常及未就绪状态
文案资产不可用给出恢复；不可创造年份。

## 不可违反
不写入未批准赛季起止年，不增加职业选择、主角捏人或家族经营设置。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
