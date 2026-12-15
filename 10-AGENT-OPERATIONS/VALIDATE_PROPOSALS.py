#!/usr/bin/env python3
import json,pathlib,sys
root=pathlib.Path(__file__).resolve().parents[1]
queue=json.loads((root/'10-AGENT-OPERATIONS/TASK_QUEUE.json').read_text())
proposal=json.loads((root/'10-AGENT-OPERATIONS/PROPOSED_WORK_ORDERS.json').read_text())
current={t['taskId'] for t in queue['tasks']}
rows=proposal['proposals']; keys={x['proposalKey'] for x in rows}
assert len(keys)==len(rows), 'duplicate proposal key'
assert len(current)==len(queue['tasks']), 'duplicate task ID'
assert proposal['purpose']=='REVIEW_ONLY_NOT_DISPATCHABLE'
for r in rows:
 assert r['status']=='PROPOSED_NOT_APPROVED' and r['authority']=='PROPOSAL_ONLY_NOT_A_TASK_ID'
 assert r['proposalKey'] not in current
 assert r['ownerRole'] in {'qa-agent','client-agent','backend-agent','art-agent','research-agent'}
 assert set(r['requiresAcceptedTasks'])<=current
 assert set(r['dependsOnProposalKeys'])<=keys
 assert all((root/p).is_file() for p in r['references'])
assert not any(x.get('status') in ('DISPATCHED','ACCEPTED') for x in rows)
seen=set(); working=set(); by={r['proposalKey']:r for r in rows}
def visit(k):
 if k in working:raise AssertionError('proposal cycle: '+k)
 if k in seen:return
 working.add(k)
 for d in by[k]['dependsOnProposalKeys']:visit(d)
 working.remove(k);seen.add(k)
for k in keys:visit(k)
# Prevent stage conflation and machine-readable dependency regression.
for domain in ('FOUNDING','FAMILY','ENTRY','RUN'):
 client=by[domain+'-CLIENT-P']; back=domain+'-BACKEND-P'
 assert back not in client['dependsOnProposalKeys'], 'backend completion incorrectly blocks client dispatch'
 assert client['requiresAcceptedInterfaceBaselineFromProposalKeys']==[back]
 assert client['requiresRuntimeArtifactsFromProposalKeys']==[back]
 assert client['completionGate']=='RUNTIME_ACCEPTED_AFTER_INTEGRATION'
qa=by['PLATFORM-QA-P']
assert qa['phase']=='PRODUCTION_READY' and qa['completionGate']=='RUNTIME_ACCEPTED'
assert qa['startRequiresBuildFromProposalKeys']==['INTEGRATION-EXEC-P']
assert proposal['dispatchSemantics']['neverAutoPromote'] is True
print(f'PASS: {len(rows)} review-only proposals; {len(current)} formal tasks; valid references, acyclic dependencies, separate start/completion gates')
