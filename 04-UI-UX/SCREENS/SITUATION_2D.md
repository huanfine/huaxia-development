# SITUATION_2D · 生活情境

**数据域：** `RUN`  
**进入条件：** ACTION_RESULT, DIALOGUE_2D, ENTRY_CONFIRM, LOCATION_OVERVIEW_2D, RUN_JOURNAL  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
RunState中的当前场景、NPC、物件、可行行动。

## 合法交互与出口
OBSERVE 查看可见处境；ACT 提交合法行动，已提交的重要行动可按注册表进入 ACTION_RESULT 查看反馈；普通自主行为不要求逐次打开或确认结果页，普通交谈可在原对话反馈。TALK 打开合法 DIALOGUE_2D。SITUATION_2D 为入局成功后的主要生活场景，LOCATION_OVERVIEW_2D 是可选浏览入口，不作为 OBSERVE、ACT 或 TALK 的额外前置关卡。其他导航按 PAGE_REGISTRY.json。合法终章由 Run 状态触发，不由 UI 路由决定。

## 异常及未就绪状态
无目标或动作不合法给可解释反馈。

## 不可违反
完整场景母版、合法动态NPC、无强制任务。真实世界时间不等于Run时间。首轮乡里空间功能与必要图层按 SCENE_ASSEMBLY_CONTRACT.md；场景异常及人物热点只呈现当前角色可知、确有合法目标的处境，不能把所有背景物件变成任务入口。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。

## 动态叙事候选（TEST_ONLY）
处境提示按事实语义去重；观察点击不提交抉择；仅合法且具有实质差异的关键选项开放滑牌。 可见对象与可提交行动分离；仅因行动资格失效不删除仍可见的人物或物件。承诺成立不提前表现资源交付或任务完成；已提交可知事实变化后重新评估热点及必要状态层。具体对照按 SCENE_ASSEMBLY_CONTRACT.md 的乡里事务与表现绑定候选；无新页面、图标体系或正式布局批准。 以 SIMULATION_PIPELINE.md 为规则权威。
