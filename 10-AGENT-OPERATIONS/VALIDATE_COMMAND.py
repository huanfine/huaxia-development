#!/usr/bin/env python3
"""Static control package validation, not a claim that external agents completed work."""
from pathlib import Path
import json, sys
R=Path(__file__).resolve().parents[1]
O=R/'10-AGENT-OPERATIONS'
errors=[]
def check(ok,msg):
 if not ok: errors.append(msg)
q=json.loads((O/'TASK_QUEUE.json').read_text(encoding='utf8'))
tasks=q['tasks']; tasks_by_id={t['taskId']:t for t in tasks}
schema=json.loads((O/'TASK_EVENT_SCHEMA.json').read_text(encoding='utf8'))
check(schema.get('constraints',{}).get('appendOnly') is True,'events must be append only')
check('ACCEPTED' in schema['eventTypes'],'accepted event missing')
for fn in ['DISPATCH_RECORD_TEMPLATE.json','DELIVERY_EVIDENCE_TEMPLATE.json','ACCEPTANCE_RECORD_TEMPLATE.json']:
 d=json.loads((O/fn).read_text(encoding='utf8'))
 check(d.get('templateOnly') is True,fn+' must be template only')
 check(d.get('taskId') is None,fn+' must not pretend to reference actual work')
for t in tasks:
 check(t.get('releaseEvidence'),'missing releaseEvidence '+t['taskId'])
 check(bool(t.get('requiredEvidenceKinds')),'missing required evidence kinds '+t['taskId'])
 check(len(t.get('requiredEvidenceKinds',[]))==len(set(t.get('requiredEvidenceKinds',[]))),'duplicated evidence kinds '+t['taskId'])
 check(t.get('evidenceAcceptanceScope') in ['DESIGN_REVIEW_ONLY','RUNTIME_VERIFICATION_REQUIRED'],'unknown evidence acceptance scope '+t['taskId'])
 check(t.get('status') in ['READY','BLOCKED'],'static queue has execution status '+t['taskId'])
 for dep in t.get('dependsOn',[]): check(dep in tasks_by_id,'bad dependency '+dep)
 for path in t.get('references',[]):check((R/path).is_file(),'missing reference '+path)
check(not any(p.name.lower().endswith('events.json') for p in O.iterdir()),'runtime evidence should not ship in package')
check((O/'VERIFY_EXTERNAL_TASK_EVENTS.py').is_file(),'missing external task verifier')
check((O/'EXTERNAL_EVENT_GATE.md').is_file(),'missing external verifier instructions')
check((O/'VISUAL_BASELINE_GATE.md').is_file(),'missing visual baseline gate')
visual=tasks_by_id.get('VISUAL-BASELINE-001')
client=tasks_by_id.get('CLIENT-001')
check(bool(visual) and visual.get('status')=='BLOCKED','visual baseline must require prerequisite review')
check(bool(visual) and set(visual.get('dependsOn',[]))=={'UX-001','ART-001','QA-PLAN-001'},'visual gate dependencies incorrect')
check(bool(client) and {'VISUAL-BASELINE-001','DATA-001'}.issubset(set(client.get('dependsOn',[]))),'client must depend on approved visual baseline and data')

# Baseline acceptance cannot silently collapse into a single unspecified artifact.
baseline_text=(O/'VISUAL_BASELINE_GATE.md').read_text(encoding='utf8')
mandatory_screens=['TARGET_PERSON_SELECTION','TARGET_PERSON_PREVIEW','RANDOM_PERSON_PREVIEW','FAMILY_HOME']
for sid in mandatory_screens:
 check(sid in baseline_text, 'visual baseline missing screen '+sid)
check('## 可执行的四页视觉—交互基线审查矩阵' in baseline_text,'missing screen-by-screen visual review matrix')
check('criterionId' in baseline_text and 'artifactRef' in baseline_text,'missing per-criterion artifact requirements')
check(bool(visual) and any('四页逐项基线表' in c for c in visual.get('acceptance',[])),'visual task missing four-screen acceptance rule')


# Full-game command traceability (planning only; no implied completion).
coverage=json.loads((O/'PAGE_TO_TASK_COVERAGE.json').read_text(encoding='utf8'))
registry=json.loads((R/'04-UI-UX/PAGE_REGISTRY.json').read_text(encoding='utf8'))
actual=[x['screenId'] for x in registry['screens']]
owned=[x['screenId'] for x in coverage['pages']]
check(len(owned)==len(set(owned)), 'duplicate screen ownership in coverage')
check(set(owned)==set(actual), 'coverage must match exactly all renderable screens')
for item in coverage['pages']:
    task=tasks_by_id.get(item['primaryTaskId'])
    check(task is not None,'missing primary task for '+item['screenId'])
    check(bool(task) and item['screenId'] in task.get('screenIds',[]),'task scope missing owned screen '+item['screenId'])
    check(item['status']=='PLANNED_NOT_DISPATCHED','coverage cannot claim external task progress')

# Every upstream dependency is acyclic and static readiness has the correct dependency semantics.
seen=set();active=set()
def visit(node):
    if node in active:
        check(False,'dependency cycle '+node);return
    if node in seen:return
    active.add(node)
    for parent in tasks_by_id[node].get('dependsOn',[]):
        if parent in tasks_by_id:visit(parent)
    active.remove(node);seen.add(node)
for tid in tasks_by_id:visit(tid)
for t in tasks:
    if t.get('dependsOn'):check(t['status']=='BLOCKED','dependent tasks must be statically BLOCKED '+t['taskId'])
check((O/'FULL_GAME_WORKSTREAMS.md').is_file(),'full-game workstream instructions missing')
# READY task definition is itself the only scoped work order. No duplicate snapshots.
ready=[t for t in tasks if t['status']=='READY']
check(len(ready)==7,'expected seven READY task definitions')
for t in ready:
 check(not t['dependsOn'] and bool(t['objective']) and bool(t['references']) and bool(t['deliverables']) and bool(t['acceptance']), 'incomplete READY work order '+t['taskId'])
check((O/'AGENT_WORK_ORDERS.md').is_file(),'missing execution guidance')
check(not (O/'FIRST_WAVE_WORK_ORDERS.md').exists(),'duplicate task snapshot must not ship')

# Production readiness must be independently constrained from design ownership.
release=json.loads((O/'PRODUCTION_READINESS_MATRIX.json').read_text(encoding='utf8'))
check(release.get('purpose')=='PRODUCTION_RELEASE_DECISION_SUPPORT','wrong production release matrix purpose')
check(release.get('semantics',{}).get('neverAutoUnlock') is True,'production must not auto unlock')
check({x['id'] for x in release.get('workstreams',[])}=={'FOUNDING','CANONICAL_FAMILY','PRE_RUN','RUN'},'missing production workstream')
for w in release.get('workstreams',[]):
 check(bool(w.get('productionGates')) and bool(w.get('runtimeEvidence')),'missing production/runtime evidence '+w['id'])
 qa=w.get('qaPlanRequirement',{})
 check(bool(qa.get('key')) and bool(qa.get('scope')) and bool(qa.get('acceptance')),'missing domain QA plan '+w['id'])
 if w['id']!='PRE_RUN':check(qa.get('key')!='entry_qa_plan','entry QA plan cannot unlock another domain '+w['id'])
 for tid in w.get('designTasks',[]):check(tid in tasks_by_id,'unknown design task '+tid)
 gate_sids={sid for g in release.get('screenGates',[]) for sid in g['screenIds']}
for sid in ['WORLD_MAP','RESIDENCES','FAMILY_HOME','SITUATION_2D','DIALOGUE_2D','RUN_END','TARGET_PERSON_SELECTION']:
 check(sid in gate_sids,'missing special production gate '+sid)
for g in release.get('screenGates',[]):
 check(bool(g.get('conditions')) and bool(g.get('forbid')),'empty screen gate')
 for sid in g['screenIds']:check(sid in actual,'unknown screen gate target '+sid)
check((O/'PRODUCTION_RELEASE_RULES.md').is_file(),'missing production release rules')
# Prevent deployment responsibility drift in the machine-readable release matrix.
local_evidence={'FOUNDING':'local_founding_transaction_tests','CANONICAL_FAMILY':'trusted_world_anchor_and_local_catchup_tests','PRE_RUN':'local_entry_transaction_tests','RUN':'local_settlement_idempotency_tests'}
legacy_evidence={'server_transaction_tests','service_transaction_tests','server_settlement_idempotency'}
for w in release.get('workstreams',[]):
 check(local_evidence.get(w['id']) in w.get('runtimeEvidence',[]),'missing local evidence '+w['id'])
 check(not legacy_evidence.intersection(w.get('runtimeEvidence',[])),'legacy mandatory server evidence '+w['id'])
check(bool(release.get('semantics',{}).get('transactionEvidenceBoundary')),'missing public transaction evidence boundary')

if errors:
 print('FAIL',len(errors));print('\n'.join(errors));sys.exit(1)
print(f'PASS: {len(tasks)} task definitions, append-only event schema, three unfilled templates, references intact')

# Check the proposed supplemental records without claiming live execution or approval.
from pathlib import Path as _ControlPath
import json as _control_json
_control_root=_ControlPath(__file__).resolve().parent
def _control_load(name):
 return _control_json.loads((_control_root/name).read_text(encoding='utf8'))
for _name in ('DISPATCH_RECORD_TEMPLATE.json','DELIVERY_EVIDENCE_TEMPLATE.json','DISPATCH_GATE_MATRIX.json'):
 _proposal=_control_load(_name)['productionControlProposal']
 assert _proposal['status']=='PROPOSED_NOT_APPROVED'
_dispatch=_control_load('DISPATCH_RECORD_TEMPLATE.json')['productionControlProposal']
assert _dispatch['inputVerification']==[] and _dispatch['executionBoundary'] is None and _dispatch['acceptancePlan']==[] and _dispatch['blockerDisposition'] is None
_delivery=_control_load('DELIVERY_EVIDENCE_TEMPLATE.json')['productionControlProposal']
assert _delivery['executedBaseline'] is None
assert all(_delivery[k]==[] for k in ('inputEvidenceRefs','actualChangeScope','invariantChecks','deviationRecords','failureRecoveryRecords','retestEvidenceRefs'))
_gate=_control_load('DISPATCH_GATE_MATRIX.json')['productionControlProposal']
assert _gate['doesNotChangePhaseRequirements'] is True and set(_gate['appliesTo'])=={'DESIGN_REVIEW','PRODUCTION_READY'}
print('PASS: proposed execution control templates remain unfilled; no live dispatch or approval')

# ART scope must cover the existing four-page acceptance; no task state changes.
from pathlib import Path as _ScopePath
import json as _scope_json
_art_scope=next(t for t in _scope_json.loads((_ScopePath(__file__).resolve().parent/'TASK_QUEUE.json').read_text(encoding='utf8'))['tasks'] if t['taskId']=='ART-001')
assert set(_art_scope['screenIds'])>=set(['TARGET_PERSON_SELECTION','TARGET_PERSON_PREVIEW','RANDOM_PERSON_PREVIEW','FAMILY_HOME'])
