# RANDOM_PERSON_PREVIEW · 随机候选族人

**数据域：** `PRE_RUN`  
**进入条件：** RUN_ENTRY_CHOICE 的随机路径，已有合法绑定名单  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
显示绑定的多候选名单、当前选中项与共享 HUD_PERSON_SNAPSHOT；名单及所选快照的身份、版本和锚点按人物快照合同。

## 合法交互与出口
VIEW_PERSON 包含绑定名单内单选及查看对应合法资料；CONTINUE 为明确提交入局并进入 ENTRY_CONFIRM 的操作，按钮语义及提交前条件按 PERSON_SELECTION_AND_SNAPSHOT.md，不以只读查看文案触发入局。可按注册表查看人物档案或返回入局方式。

## 异常及未就绪状态
空名单、名单失效、快照未加载或资格变化时分别反馈，停止确认；不隐式重抽。

## 不可违反
候选数量来自实际名单；不固定三人、不招募、不承诺奖励。候选区使用 UI_PERSON_ROW 同源变体，与指定预览共用快照布局；具体位置见布局候选，不视为正式视觉批准。

## 公共执行与验收
人物展示与选择按 PERSON_SELECTION_AND_SNAPSHOT.md；导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
