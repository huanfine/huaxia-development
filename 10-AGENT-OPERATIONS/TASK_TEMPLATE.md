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
