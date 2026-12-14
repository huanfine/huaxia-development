# 华夏世家：汉魏风骨｜统一开发包

唯一执行入口：`00-START-HERE/START.md`；开工顺序：`00-START-HERE/CODEX_KICKOFF.md`。本包供策划、历史内容、美术与研发交接，不是可运行游戏源码。

- 正式任务定义：`10-AGENT-OPERATIONS/TASK_QUEUE.json`；签发和签收须有外部真实证据。
- 现行玩法、世界、页面、数据及技术契约分别在 01–07；未决项以 `00-START-HERE/DECISIONS_PENDING.md` 为准。
- 正式美术现行准入方法（隔离生产路线验证见 CURRENT_PRODUCTION_BASELINE）：GPT 按页面/场景契约先生成完整母版，用户确认后拆必要图层，Codex 按母版实现。禁止旧部件拼装与手写UI替代；本包没有正式运行美术。
- `05-ART-ASSETS/` 为规范和资源索引；`11-REVIEW-ASSETS/` 仅保留明确用途的视觉参考；`09-REFERENCES/` 为历史资料和研究约束；`13-RUNTIME-ASSETS/` 为正式运行白名单（当前为空）。
- 校验：完整只读检查及依赖见 `08-QA/PACKAGE_INTEGRITY.md`；接包先核对实际 Git 提交或适用原归档 SHA256 及清单，按实际执行记录覆盖范围。
- 先验证原始包，再在受控修改后执行 `python3 -B 08-QA/REBUILD_MANIFEST.py --allow-change README.md`（示例；每个实际变更路径重复传入 `--allow-change`，含新增与删除），再运行全部只读检查。重建不自动更新资源索引，路径声明不代表批准，不证明真机运行或任务完成。

只维护本统一包。业务源码、签收证据和实际设备运行产物在独立工作区，不复制旧归档、拒绝稿或历史工单到执行目录。
