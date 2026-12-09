# ACTION_RESULT · 行动反馈

**数据域：** `RUN`  
**进入条件：** DIALOGUE_2D, SITUATION_2D  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
ActionResult、runEventId、公开可知后果。

## 合法交互与出口
VIEW_RESULT 仅查看已提交行动反馈；返回 SITUATION_2D 或按注册表查看 RUN_JOURNAL。浏览、返回与重开结果不提交行动、不推进局内时间、不重复消费。后续业务推进由 SIMULATION_PIPELINE.md 的统一调度与合法命令决定；页面浏览不是推进前置条件，普通自主行为无需逐次确认。

## 异常及未就绪状态
合法尝试被拒或未履约时，可显示已提交且角色可知的时间、资源或关系后果；不虚构奖励。未获准执行的非法或陈旧命令只显示校验原因及合法恢复操作，不伪造 ActionResult 事实。去重命令不得重播消费。

## 不可违反
无未经授权的金币经验或固定事件。不可虚构奖励、数值

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。

## 动态叙事候选（TEST_ONLY）
结果仅渲染已提交的因果事实，引用 actionId/factId；隐藏原因不得泄露，重复提交不产生重复后果。承诺成立、实际履约、合法拒绝及非法命令校验反馈不得使用同一成功文案；只呈现实际可知的变化与期限。文案样板统一见 CONTENT_AND_ART_DELIVERY_GUIDE.md，以 SIMULATION_PIPELINE.md 为规则权威。
