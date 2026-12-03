# 包内资源一致性
`RESOURCE_SYNC_INDEX.json` 记录实际保留的独立资源与必要地理定位数据，`ASSET_REVIEW_EXTERNAL.json` 记录真实物理路径的隔离视觉参考。`ASSET_CATALOG.json` 与 `CURRENT_ASSET_INDEX.json` 标注用途、来源、状态及哈希。无旧逻辑路径恢复、无历史归档副本、无候选运行包。`13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json` 是正式运行白名单，当前为空。执行 `python3 08-QA/VERIFY_RESOURCE_SYNC.py`；更新资源后重建清单，不自动审批。
