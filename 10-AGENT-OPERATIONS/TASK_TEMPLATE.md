# Agent 任务单模板

```yaml
taskId: TASK-IDENTIFIER
ownerRole: art-agent
status: READY
objective: "要验证或交付的唯一目标"
references:
  - 04-UI-UX/SCREENS/TARGET_PERSON_SELECTION.md
  - 05-ART-ASSETS/VISUAL_SYSTEM.md
prerequisites: []
screenIds: [TARGET_PERSON_SELECTION]
inputs:
  - "由上游交付的资产/数据契约"
deliverables:
  - "可独立检查的交付物及文件形式"
acceptance:
  - "可实际验证的通过条件"
prohibitions:
  - "禁止虚构数值、历史等"
blockers:
  - "若条件不成立，返回明确阻塞"
evidence:
  - "测试截图/构建日志/源文件/审批记录"
```

提交时另附 `TASK_REPORT.md`，包括 `taskId`、提交制品路径、已实现范围、实测命令与结果、未完成范围、阻塞项、与需求不同之处、是否请求正式验收。

**注意：** 以上是字段示例，不代表示例任务已经签发。任务生效以 `TASK_QUEUE.json` 中的正式条目及协调 Agent 的指派为准。

## 实际工作单补充字段（整改候选）
在既有签发记录中填写 inputVerification（逐项来源、版本、实际可访问性、适用范围、许可/批准及证据）、executionBoundary（可改范围、不可变约束、目标版本、允许工具/执行能力验证）、acceptancePlan（验收条目与方法、环境、独立审核人、反例）、blockerDisposition（阻塞及可继续的隔离工作）。不得把模板空值当已核验。实际执行版本、差异、失败根因及复验记录放入原交付证据索引。无需新任务或新审批体系。
