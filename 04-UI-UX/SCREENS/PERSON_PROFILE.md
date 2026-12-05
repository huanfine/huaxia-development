# PERSON_PROFILE · 人物档案

**数据域：** `ENTRY_SCOPED`  
**进入条件：** 当前授权数据域的合法注册调用方  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
概览、能力、经历、关系四组只读信息；可见姓名、年龄、身份及已有事实按调用方裁剪。

## 合法交互与出口
VIEW 浏览资料，关闭或返回仅回合法调用方 CALLER，不创建 Run。

## 异常及未就绪状态
缺少可见资料展示空态或受限说明；调用方失效拒绝越权显示。

## 不可违反
禁止从启动页直接进入，禁止混用真实家族、入局前和 Run 未来，禁止虚构属性评分、技能树及等级；档案不是免费指定入口。

## 公共执行与验收
人物展示与选择按 PERSON_SELECTION_AND_SNAPSHOT.md；导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
