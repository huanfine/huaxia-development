# SITUATION_2D · 生活情境

**数据域：** `RUN`  
**进入条件：** ACTION_RESULT, DIALOGUE_2D, ENTRY_CONFIRM, LOCATION_OVERVIEW_2D, RUN_JOURNAL  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
RunState中的当前场景、NPC、物件、可行行动。

## 合法交互与出口
OBSERVE 查看可见处境；ACT 提交合法行动后进入 ACTION_RESULT；TALK 打开合法 DIALOGUE_2D。其他导航按 PAGE_REGISTRY.json。合法终章由 Run 状态触发，不由 UI 路由决定。

## 异常及未就绪状态
无目标或动作不合法给可解释反馈。

## 不可违反
完整场景母版、合法动态NPC、无强制任务。真实世界时间不等于Run时间。首轮乡里空间功能与必要图层按 SCENE_ASSEMBLY_CONTRACT.md；场景异常及人物热点只呈现当前角色可知、确有合法目标的处境，不能把所有背景物件变成任务入口。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。

## 动态叙事候选（TEST_ONLY）
处境提示按事实语义去重；观察点击不提交抉择；仅合法且具有实质差异的关键选项开放滑牌。 以 SIMULATION_PIPELINE.md 为规则权威。

本页为入局后主要生活场景；地点观察是可选浏览，普通自主行为不强制逐次打开结果页，普通交谈可在原对话反馈。可见对象与可提交行动分离：仅行动资格失效不删除仍可见的对象；承诺不提前表现资源交付或完成；已提交可知事实变化后重验热点及必要状态层。按 SCENE_ASSEMBLY_CONTRACT 和 SIMULATION_PIPELINE 执行，不新增路由、布局或任务图标。

## 中断恢复与返回候选（TEST_ONLY）
按 ROUTE_AND_STATE_CONTRACT 恢复原 Run 及原待决上下文；暂停仍暂停。返回宗族仅导航，不等于放弃、结算、暂停命令或时钟推进。仅 active 中合法提交的自然终章事实触发 RUN_END；不新增正式返回或放弃控件。
