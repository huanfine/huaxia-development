# FAMILY_NAMING · 题名立族

**数据域：** `PRE_FAMILY`  
**进入条件：** FAMILY_PREVIEW  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
输入或确认家族展示名 familyDisplayName，绑定已选历史氏族配置及同一有效家族草案。命名对象是宗族，不是玩家昵称；不得借命名改变历史氏族身份。

## 合法交互与出口
CONFIRM_CREATE 按 06-DATA-CONTRACTS/TRANSACTIONS_AND_VERIFIABILITY.md 执行幂等立族事务；仅收到已合法提交的 familyId 和真实家族状态后进入 FAMILY_HOME。BACK 返回 FAMILY_PREVIEW，不提交、不另行生成草案。

## 异常及未就绪状态
非法名称依据正式策略提示；提交中禁重复；失败不显示成功。

## 不可违反
名称长度、重名及具体命名规则按 D-FAMILY-01 待决；不得预填固定姓氏或以示例限制冒充正式规则。不增加独立建族完成页面。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
