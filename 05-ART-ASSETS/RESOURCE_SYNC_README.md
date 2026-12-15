# 包内资源一致性
`RESOURCE_SYNC_INDEX.json` 记录实际保留的独立资源与必要地理定位数据，`ASSET_REVIEW_EXTERNAL.json` 记录真实物理路径的隔离视觉参考。`ASSET_CATALOG.json` 与 `CURRENT_ASSET_INDEX.json` 标注用途、来源、状态及哈希。无旧逻辑路径恢复、无历史归档副本、无候选运行包。`13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json` 是正式运行白名单，当前为空。执行 `python3 08-QA/VERIFY_RESOURCE_SYNC.py`；更新资源后重建清单，不自动审批。

## 资产入库阶段边界
参考索引永久保持非运行用途；正式资产仅登记在运行白名单，禁止将参考原图直接移入运行目录。资源同步校验递归核对运行目录、唯一资产 ID/路径、实际字节长度与哈希、源母版和审批/许可引用；这些仅为结构预检，不证明审批真实性。准入规则候选见下节；当前候选未获批准，白名单仍为空。清单重建与完整性校验均拒绝符号链接及已知临时缓存，显式变更范围不能豁免。

## 正式准入候选（version 1，待产品批准；不是实际资产授权）

沿既有运行白名单，不另建资产状态库。参考与研究索引永久非运行用途。白名单的 admissionPolicy 只有 PROPOSED_NOT_APPROVED / APPROVED 两态：候选状态必须为空，批准状态须引用实际产品负责人政策批准证据。真实资产数决定清单状态（BLOCKED_NO_APPROVED_ASSETS / APPROVED_ASSETS_PRESENT），不再要求永久为空。

每个拟准入资产须登记实际路径、字节数、SHA-256、唯一 assetId、母版引用 masterAssetRef、真实母版审批引用 masterApprovalRef、producerRole、VISUAL_APPROVED 和 APPROVED_FOR_PRODUCTION，并以 masterApproval、licenseEvidence、runtimeEvidence 分别引用实际产品审批、商用许可审核、独立运行 QA 记录。证据引用包含 path、sizeBytes、sha256；首次实际批准后，在本文件所在目录下创建 `ADMISSION-EVIDENCE` 子目录保存证据 JSON，不进入运行资源；当前无真实证据，不创建占位目录或文件。每条证据须带 kind、policyVersion、actorRole、decision、sourceRef；三条资产证据还须绑定同一 assetId、assetSha256、masterAssetRef。政策批准 kind 为 ADMISSION_POLICY_APPROVAL；资产证据 kind 为 MASTER_APPROVAL / LICENSE_APPROVAL / RUNTIME_VALIDATION。权限分别为 product-owner / research-agent / qa-agent；实际身份、母版原件、许可内容与运行结果须独立人工复核，结构校验不能证明来源真实。证据不得用合成记录冒充，引用不得仅指向本清单自身。

批准此候选之前，不改变 admissionPolicy 当前值。首次实际准入使用经独立核验的真实证据，并按 CHANGE_CONTROL 同步受影响的 UI 组件、场景绑定与构建产物检查；已准入单项资产不代表全页、全场景或微信版本已通过。候选组装继续沿既有 V4 TEST_ONLY 边界。未批准母版或生产路径不因新校验器而自动解锁。校验器在临时目录内以合成正反例验证准入，测试产物不进入包。审批和入库必须使用真实变更，不得仅修改状态字符串。
