# 完整母版的运行时还原与资源管线

本文件约束表现层，不决定游戏业务规则。美术生产与审批顺序以 `VISUAL_SYSTEM.md` 为准，场景数据/实例以 `SCENE_ASSEMBLY_CONTRACT.md` 为准。

## 运行时层级
1. `SceneBackground`：获批完整场景的无动态信息背景，允许固定地形、建筑、静态树木和静态光影保留于同一构图；不得绑定具体姓氏或人物事实。
2. `SceneStateLayers`：仅有必要的独立可变物件、状态变化和前景遮挡，按母版的相机、锚点与层级对齐。
3. `ActorsAndOcclusion`：授权人物、稳定 visualId、合理脚点、独立立绘及必要遮挡；无复杂寻路。
4. `OptionalEffects`：在真实对象和设备性能允许时启用炊烟、水面、环境光、局部景深等；不默认每场景都有水或天气效果。
5. `WorldInteractionUI`：语义热点、可观察异常与合法行动入口；点击不直接提交业务状态。
6. `ScreenHUD`：从获批整页母版提取的同源组件、独立动态文字和数据。名册可回收，预览共用身份快照；世界时间与Run时间绝不混用。

世界地图依可信地理坐标渲染，分块/缩放只改变表现，独立叠加合法地点标记与HUD；MAP_ANCHORED 不等于可进入。局部场景独立加载并保持相同 SceneInstance。

## 资产与设备
每项登记 assetId、sourceFile、masterAssetRef、masterApprovalRef、assetType、screenIds、locationId/visualId（适用时）、尺寸、pivot、层级、依赖、许可、hash、状态与fallback。人物资产登记及派生遵从 SCENE_ASSEMBLY_CONTRACT 的人物身份与变化规则；同一 visualId 的不同用途制品各有实际 assetId、母版来源与批准证据，按当前授权身份、状态与相机选择，不以相似文件名或随机图集索引替代绑定。压缩产物记录源/输出哈希、尺寸、格式、质量和实测证据，不覆盖母图。完整候选不等于已拆分正式资源；正式发布只加载运行白名单，候选和研究不得全量导入构建。

按需加载、释放非当前资源、测量真实包体与峰值内存。高清1125×2436贴图ASTC 6×6仅块数据理论量约1.16 MiB，仍需计算图集、缓存、替代格式和帧缓存；不预设低端机帧率。ASTC/ETC2、PNG/WebP及可选效果依真实微信设备和引擎兼容性决定；设备不支持时明确降级，不改变玩法事实。地图成组缩放时重新验证地理位置；不可单独缩放一层引起漂移。首期仅采用预绘制2D；相机与生活空间方向遵循 SCENE_ASSEMBLY_CONTRACT.md，实时3D不在当前生产范围。

## 隔离 V4 的实际装配证据
仅按 SCENE_RUNTIME_BINDING.json 的 v4ProductionPathCandidate 在真实 Creator 验证独立背景、遮挡、人物与组件候选。记录源与输出 SHA256、实际画布和裁切、脚点、层级、可点击语义、组件复用以及 A/B 布局替换后的实际规则结果；不得用相似重绘代替同源对话裁切。完整效果截图为整体审查制品，不是可编辑资源本身，也不要求全部资源来自截图。实际微信设备测试独立，不能由 Web Preview 替代。当前正式 ScreenHUD 来源约束与运行准入不变。
