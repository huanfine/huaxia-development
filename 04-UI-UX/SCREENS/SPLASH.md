# SPLASH · 启动

**数据域：** `BRAND`  
**进入条件：** 应用启动或合法重新进入游戏流程  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
游戏品牌「华夏世家」、第一赛季名称「汉魏风骨」及进入操作。独立开篇画面，不以宗族首页或局内生活画面替代启动母版。

## 合法交互与出口
ENTER 的首次建族主流程为 ERA_INTRO；已有合法宗族或已授权 Run 的恢复按 ROUTE_AND_STATE_CONTRACT.md 的启动与中断恢复规则执行，不重复触发建族。具体恢复入口与优先序仍待审批，不新增启动控件。

## 异常及未就绪状态
等待/资源缺失时有清晰启动状态。

## 不可违反
仅展示品牌与进入动作；无资源HUD、角色姓名或具体家族状态。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。

## 启动恢复候选（TEST_ONLY）
按 ROUTE_AND_STATE_CONTRACT 的单当前 Run 候选判定，不将恢复失败当成首次建族；保留原事务、待决抉择或自然终章。仅测试，不新增正式控件或生产优先序。
