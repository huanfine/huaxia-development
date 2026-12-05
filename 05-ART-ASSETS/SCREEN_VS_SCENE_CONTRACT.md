# 页面类型、场景镜头与美术交接

| 页面类型 | 适用范围 | 视觉职责 |
|---|---|---|
| ILLUSTRATION_SCREEN | SPLASH、ERA_INTRO | 独立开篇画面，不得把宗族首页当启动封面 |
| DATA_UI_SCREEN | 建族、资料、名册、预览、世界地图UI、行动结果等 | 数据与列表、合法人物肖像，不冒充局内场景 |
| WORLD_SCENE_SCREEN | FAMILY_HOME、LOCATION_OVERVIEW_2D、SITUATION_2D、DIALOGUE_2D | 完整场景母版、独立人物、热点及必要动态层 |

逐页类别以 SCENE_RUNTIME_BINDING.json 为准。UI页面职责与合法操作由对应页面合同定义；视觉生产、参考、统一组件和安全区遵从 VISUAL_SYSTEM.md；空间镜头与同源装配遵从 SCENE_ASSEMBLY_CONTRACT.md；原始画布遵从 MAP_AND_SCENE_CANVAS_POLICY.md。

资料页不强制使用生活场景机位。ACTION_RESULT 为资料结果页，若附场景必须使用原有实例，不新增场景绑定要求。交接仅包含对应页面类别所需的资源和真实字段，不以示意图代替母版或可编辑资源。
