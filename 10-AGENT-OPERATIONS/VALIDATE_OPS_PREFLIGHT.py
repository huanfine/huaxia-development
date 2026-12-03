#!/usr/bin/env python3
"""Checks an empty preflight template and current task references; not real dispatch readiness."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]; o=r/'10-AGENT-OPERATIONS'
q=json.loads((o/'TASK_QUEUE.json').read_text(encoding='utf8'))
t=json.loads((o/'OPS_READINESS_TEMPLATE.json').read_text(encoding='utf8'))
ready={x['taskId'] for x in q['tasks'] if x['status']=='READY'}
assert t['templateOnly'] and t['purpose']=='OPS_FIRST_WAVE_PREFLIGHT_NOT_EVENT'
assert {x['taskId'] for x in t['tasks']}==ready
assert len(t['tasks'])==len(ready)
assert all(x['preflightDecision']=='HOLD' and x['dispatchRecordId'] is None for x in t['tasks'])
assert t['releaseZipSha256'] is None and t['authorizedIssuerId'] is None
assert (o/'OPS_FIRST_WAVE_LAUNCH.md').is_file()
print(f'PASS: {len(ready)} READY tasks mapped; template unfilled; no events issued')
