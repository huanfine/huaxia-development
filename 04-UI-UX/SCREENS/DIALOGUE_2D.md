# DIALOGUE_2D · 人物对话

**数据域：** RUN  
**进入条件：** LOCATION_OVERVIEW_2D, SITUATION_2D  
**设计状态：** CURRENT_SPEC；**美术审批：** NOT_VERIFIED

## 页面职责与绑定
沿用进入前的 SceneInstance、场景源及 NPC visualId。NPC Belief 仅用于判断可知信息及合法回应，不直接展示私有底线。UI_STATUS 展示 RunClock；世界锚点如获准展示则明确区分，不使用实时世界时间代替局内时间。

## 两种交互状态
普通交谈：同源场景局部放大、左侧独立人物立绘、说话者与可知对话正文、规则允许的交谈/询问/证据/承诺等动作。没有关键决定不出现滑牌，不强制凑选项。
关键抉择：仅在既有规则判定需要玩家判断时显示横向决策牌；呈现行动、可知条件、实际代价及不确定性。横滑只预览，点按独立确认才提交并重验版本。无固定牌数、不强制卡面插画、不展示虚构成功率。具体触发阈值按 D-SIM-01 待审规则，不由美术决定。

## 异常及恢复
拒绝、反提议、缺席、无合法动作、陈旧版本及断线分别显示真实原因与可用恢复。通用 loading/success/empty/invalid/failure 见 ROUTE_AND_STATE_CONTRACT.md。确认失败不假装成功，不重复消耗，不直接改写真实宗族。经已登记 PERSON_PROFILE 只读导航返回时，保留原 Run、SceneInstance、对话和待决 decisionId 的合法上下文；返回不是确认，若状态已失效则按当前版本重新核验而非重播旧行动。浏览期间的局内时间处理以 SIMULATION_PIPELINE 的已批准规则或隔离测试配置为准。

## 文案制作边界（TEST_ONLY）
复用 CONTENT_AND_ART_DELIVERY_GUIDE.md 的动态叙事样板；普通交谈与关键抉择分别读取实际可知信息及当前合法动作。对话不能提前宣告待决行动成功；尚未表达的NPC意愿不能显示为已说出的话。确认按钮绑定实际选中的动作及决策版本，文案不决定行动资格；实际代价未知则明确不确定，不用虚构数值填充。

## 美术与验收
第二张代表页为关键抉择状态，在 FAMILY_HOME 确认后制作。普通与关键布局候选统一引用 UI_COMPONENT_CONTRACT.json；相机与局部放大按 SCENE_ASSEMBLY_CONTRACT.md，公共组件及设备约束按 VISUAL_SYSTEM.md。不得换场景、换人物、加入任务大厅或未经批准的操作。验收同源身份、合法动作、预览与提交分离及局内时间；缺真实源或布局审批时不继续出图。
