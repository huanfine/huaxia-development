#!/usr/bin/env python3
"""Static consistency checks for proposed vertical-slice contracts; not engine/runtime validation."""
import json, pathlib, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
read=lambda p:json.loads((ROOT/p).read_text(encoding='utf8'))
registry=read('04-UI-UX/PAGE_REGISTRY.json')
entry=read('06-DATA-CONTRACTS/ENTRY_VERTICAL_SLICE.json')
visual=read('05-ART-ASSETS/SCENE_RUNTIME_BINDING.json')
matrix=read('08-QA/ENTRY_STATE_ACCEPTANCE_MATRIX.json')
ids={x['screenId'] for x in registry['screens']}
flowids={x['nodeId'] for x in registry['flowNodes']}
errors=[]
def require(ok,msg):
 if not ok: errors.append(msg)
all_classes=[v for ss in visual['screenClasses'].values() for v in ss]
require(len(all_classes)==len(set(all_classes)),'duplicate scene screen class')
require(set(all_classes)==ids,'scene classes must cover all 24 screens exactly')
require('ENTRY_CONFIRM' not in all_classes,'process gate cannot be renderable screen')
require(entry['scope']=='ENGINEERING_INTERFACE_PROPOSAL','missing proposal scope')
require(visual['scope']=='ENGINEERING_INTERFACE_PROPOSAL','missing proposal scope')
c=visual['controlledSceneRequirements']
require(c['fullMasterRequired'] and not c['freeBuildingAssemblyAllowed'] and not c['runtimeAdmissionApproved'],'scene approval or assembly boundary drift')
require(c['sameLocationSceneInstanceAcrossDialogue'] and not c['dynamicDataMayBeBaked'],'scene state projection boundary drift')
require(c['productionOrder']==['SEMANTIC_REQUIREMENTS','FULL_SCENE_MASTER','USER_APPROVAL','EXTRACT_REQUIRED_LAYERS','REGISTER_AND_VALIDATE','ENGINE_RECONSTRUCTION'],'master production order drift')
require(matrix['scope']=='TEST_SPEC_ONLY','fixtures must not become product rules')
require(len(matrix['rows'])==len({r['id'] for r in matrix['rows']}),'duplicate scenario test IDs')
require(all(r['screen'] in ids|flowids for r in matrix['rows']),'matrix refers to unknown screens')
for r in entry['routes']:
 require(r['source'] in ids|flowids,'route unknown source '+r['source'])
 require(r['target'] in ids|flowids|{'CALLER_PREVIEW'},'route unknown target '+r['target'])
 require(r['guards'] and r['mutation'],'route has no guard or mutation')
for sid in ['TARGET_PERSON_SELECTION','TARGET_PERSON_PREVIEW','RANDOM_PERSON_PREVIEW','FAMILY_HOME','SITUATION_2D']:
 require(sid in visual['requirementsByScreen'],'component requirements missing: '+sid)
require('personId' in entry['snapshotIdentity']['required'] and 'visualId' in entry['snapshotIdentity']['required'],'identity keys missing')
require('FREE_REDRAW' in entry['unsupportedDefaultBehaviors'],'unauthorized redraw not blocked')
require(any(r['condition']=='familyRevision stale' for r in matrix['rows']),'missing stale revision scenario')
require(any('idempotency key' in r['condition'] for r in matrix['rows']),'missing idempotency scenarios')
require(entry['sourceOfTruth']['family']=='CANONICAL_FAMILY_LOCAL','entry contradicts local-first architecture')
require(entry['sourceOfTruth']['entitlement']=='SERVER_VERIFIED_ONLY','public entitlement verification removed')
random_route=next(r for r in entry['routes'] if r['source']=='RANDOM_PERSON_PREVIEW')
require('selectedPersonInBoundCandidateList' in random_route['guards'],'random candidate guard missing')
commit=next(r for r in entry['routes'] if r['source']=='ENTRY_CONFIRM' and r['action']=='APPROVED')
require(set(['entryTransactionCommitted','eligibilityRevalidated','applicableEntitlementVerified','approvedCostAppliedOnce']).issubset(commit['guards']),'entry transaction guards missing')
require(any(r['condition']=='eligibilityPolicyApproved=false' for r in matrix['rows']),'policy error scenario drift')
require('applicableRandomCandidateBindingRevalidated' in commit['guards'],'missing random list revalidation at commit')
require(all(any(r['id']==i and r['screen']=='ENTRY_CONFIRM' and r['expectedState']==s for r in matrix['rows']) for i,s in [('T22','invalid'),('T23','invalid'),('T24','success')]),'missing transaction-level candidate/retry test specifications')
if errors:
 print('FAIL:',len(errors));print('\n'.join(' - '+s for s in errors));sys.exit(1)
print(f'PASS: {len(ids)} screen classes, {len(entry["routes"])} guarded transitions, {len(matrix["rows"])} acceptance scenarios')
