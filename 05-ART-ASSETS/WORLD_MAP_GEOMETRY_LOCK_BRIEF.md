# 世界地图：GEOMETRY_LOCK 研究输入说明

## 研究目标（非任务签发）
制作**不含 UI 的完整宽幅地图地理线稿母版**，用来锁定自然地理的相对位置和完整范围，再进行水墨美术。当前是 `MODERN_REFERENCE_ONLY`，不是汉魏时期定稿地图。

## 输入
- `09-REFERENCES/HISTORICAL_MAP/GEO_PROTOTYPE_ROUND10/land_outline_MODERN_TEST_ONLY.geojson`：现有带来源说明的现代轮廓测试数据；其分辨率不足以批准正式地理底图；正式生产要改用审核过的授权版本并保留哈希。
- `09-REFERENCES/HISTORICAL_MAP/HISTORICAL_TO_ART_GATE.json`和 `ADMISSION_RULES.md`；历史地点无坐标审查证据时不画。

## 候选交付
1. 原始幅面非 375×812 的地图几何线稿，可按投影/范围设计，**不得添加手机框、标题、品牌章、行政线、假古城、假水系**。
2. 数据来源、坐标范围、渲染方式、许可及现有不足的简洁说明。
3. 后续水墨覆盖层的艺术语言指南，但**不能通过生成模型重新自由发明地理形状**。
4. 单独的 UI 视口效果稿仅在地图底稿与美术图层获准后制作。

## 验收边界
画布、几何锁定及生产顺序统一按 MAP_AND_SCENE_CANVAS_POLICY.md；地图美术验收按 MAP_ART_ACCEPTANCE_GATE.md。研究候选不代表正式历史地图批准，不改变任务队列，不包含 Cocos 编码。
