#!/usr/bin/env python3
from pathlib import Path
import json,sys,subprocess
root=Path(__file__).resolve().parents[1];ops=root/'10-AGENT-OPERATIONS';errors=[]
def ck(ok,msg):
 if not ok:errors.append(msg)
q=json.loads((ops/'TASK_QUEUE.json').read_text());m=json.loads((ops/'DISPATCH_GATE_MATRIX.json').read_text());r=json.loads((ops/'SKILL_ROUTING_REGISTRY.json').read_text())
ids=[x['taskId'] for x in q['tasks']];ck(len(ids)==17 and len(set(ids))==17,'task ids count or uniqueness')
ck(len([t for t in q['tasks'] if t['status']=='READY'])==7,'READY count');ck(len([t for t in q['tasks'] if t['status']=='BLOCKED'])==10,'BLOCKED count')
ck(m['neverAutoDispatch'] and m['neverAutoAccept'],'automatic authorization forbidden')
ck([p['id'] for p in m['phases']]==['DESIGN_REVIEW','PRODUCTION_READY','RUNTIME_ACCEPTED'],'phase names/order')
design=m['phases'][0];ck('device_runtime_evidence' in design['notRequired'] and 'all_domain_qa_plan_signoffs' in design['notRequired'],'design should not require production QA/device')
prod=m['phases'][1];ck('applicable_domain_qa_plan_accepted' in prod['required'] and 'unrelated_domain_qa_plan_signoffs' in prod['notRequired'],'production requires only applicable QA')
ck(r['registryStatus']=='CANDIDATE_NOT_INSTALLED' and all(x['status']=='CANDIDATE' for x in r['skills']),'candidate skills must stay disabled')
ck(all(set(x['taskIds']).issubset(ids) for x in r['skills']),'unknown task id in skill registry')
ck(all(t['status'] in ['READY','BLOCKED'] for t in q['tasks']),'external status in static queue')
ck(not list(root.rglob('*events.json')),'live events must not ship')
for fn in ['DISPATCH_DECISION_PLAYBOOK.md','COMMAND_INTEGRATION_CHECKLIST.md','SKILL_ROUTING_POLICY.md','DOMAIN_QA_HANDOFF.md']:
 ck((ops/fn).exists(),'missing '+fn)
if errors:print('FAIL:',*errors,sep='\n');sys.exit(1)
# Synthetic event-gate regression only; not actual task acceptance.
result=subprocess.run([sys.executable,'-B',str(ops/'VERIFY_EXTERNAL_TASK_EVENTS.py'),'--self-test','--package-sha256','a'*64])
if result.returncode:sys.exit(result.returncode)
print('PASS: dispatch phase separation, 17 tasks, candidate skill permissions and no live events')
