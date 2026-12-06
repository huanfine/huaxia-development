# FAMILY_PREVIEW · 家门初立

**数据域：** `PRE_FAMILY`  
**进入条件：** CLAN_CANDIDATES, CLAN_LIBRARY, FAMILY_NAMING  
**设计状态：** `CURRENT_SPEC`；**美术审批：** `NOT_VERIFIED`

## 页面职责与绑定
展示已选历史氏族及本次合法生成的初始家族草案：族人、关系与居地。预览数据不等于已持久化的真实宗族；返回命名页前后的同一草案必须保持身份与事实一致；草案生成及亲属、年龄、居地、经历一致性遵从 WORLD_AND_FAMILY.md，命名提交遵从立族事务，不因页面重新进入而再生成成员。

## 合法交互与出口
CONFIRM_PREVIEW 确认当前有效草案后进入 FAMILY_NAMING，不执行立族事务；BACK -> CLAN_LIBRARY。更换历史氏族后不得继续使用不匹配的旧草案。

## 异常及未就绪状态
生成中显示明确状态；失败阻止确认。

## 不可违反
人数、年龄、关系和居地来自实际草案；不固定人物、财富或豪宅，不提供未批准的重抽或经营操作。未完成生成不得确认。

## 公共执行与验收
通用导航、运行状态及恢复按 ROUTE_AND_STATE_CONTRACT.md；组件、尺寸、安全区与布局按 UI_COMPONENT_CONTRACT.json；美术与资产按 VISUAL_SYSTEM.md；共性验收按 08-QA/ACCEPTANCE.md。
