# RUN_ENTRY_CHOICE · 选择入局方式

**数据域：** `PRE_RUN`  
**进入条件：** FAMILY_HOME 的合法入局导航，或 RANDOM_PERSON_PREVIEW、TARGET_PERSON_SELECTION 的合法返回；返回不重抽、不消耗权益  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
读取真实家族资格概况与已核验指定权益状态，展示随机和指定两种方式；具体资格、权益及名单规则按 RUN_ENTRY_AND_LIFECYCLE.md。

## 合法交互与出口
RANDOM 为默认入局方式，生成或恢复合法绑定名单后进入 RANDOM_PERSON_PREVIEW；TARGET_CARD 核验指定权益后进入 TARGET_PERSON_SELECTION；返回 FAMILY_HOME 不消耗权益。

## 异常及未就绪状态
无合格族人禁随机；卡权益未知/失效不放行。

## 不可违反
不在本页直接选择族人，不跳过入局方式页或核验流程；未批准的卡库存、价格、免费次数不得展示为正式数据。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
