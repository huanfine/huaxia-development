# TARGET_PERSON_PREVIEW · 指定族人预览

**数据域：** `PRE_RUN`  
**进入条件：** TARGET_PERSON_SELECTION 已合法单选  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
显示同一 personId/visualId 的真实快照和已核验权益状态；与随机预览共用 HUD_PERSON_SNAPSHOT。

## 合法交互与出口
VIEW_PERSON 查看合法资料；CONTINUE 为明确提交入局并进入 ENTRY_CONFIRM 的操作，按钮语义及提交前条件按 PERSON_SELECTION_AND_SNAPSHOT.md，不以只读查看文案触发入局。按注册表查看人物档案或返回指定名册。

## 异常及未就绪状态
快照或权益失效停止确认，依合法恢复方式返回；失败不显示已入局。

## 不可违反
不得在预览页重新选择人物，不新增卡库存、价格或收益预测，不用无身份人像或虚构居地。

## 公共执行与验收
人物展示与选择按 PERSON_SELECTION_AND_SNAPSHOT.md；导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
