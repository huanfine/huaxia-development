# TARGET_PERSON_SELECTION · 指定族人

**数据域：** `PRE_RUN`  
**进入条件：** RUN_ENTRY_CHOICE 的已核验指定权益路径，或 TARGET_PERSON_PREVIEW 的合法返回；均重验当前可用授权与资格  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
展示权益覆盖的真实名册及合法资格状态；每行身份、头像、姓名/关系/居地与选中反馈按人物快照合同。

## 合法交互与出口
CHOOSE_ELIGIBLE 单选，点击查看所选族人进入 TARGET_PERSON_PREVIEW；按注册表查看人物档案或返回入局方式。

## 异常及未就绪状态
权益无效、空列表、加载失败、资格变化分别反馈；不可选者不得确认。

## 不可违反
一行一人、高密度可滚动名册，尽量多显示候选，不固定人数或使用大幅人物卡。列表点击不创建 Run。

## 公共执行与验收
人物展示与选择按 PERSON_SELECTION_AND_SNAPSHOT.md；导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
