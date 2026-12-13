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
require(set(commit['guards'])=={'entryTransactionCommitted','entrySceneAuthorized'},'committed-entry render guards must not revalidate new-entry eligibility')
require(set(commit.get('newTransactionChecks',[]))=={'eligibilityRevalidated','applicableEntitlementVerified','approvedCostAppliedOnce','applicableRandomCandidateBindingRevalidated'},'new entry transaction checks missing or drifted')
require(any(r['condition']=='eligibilityPolicyApproved=false' for r in matrix['rows']),'policy error scenario drift')
require('applicableRandomCandidateBindingRevalidated' in commit['newTransactionChecks'],'missing random list revalidation for new commit')
rows_by_id={r['id']:r for r in matrix['rows']}
require(rows_by_id['T03']['expectedState']=='success' and rows_by_id['T03']['enabledActions']==['RANDOM'] and rows_by_id['T03']['requiredError'] is None,'invalid target entitlement must not block valid random entry')
require(rows_by_id['T02']['expectedState']=='empty' and rows_by_id['T02']['enabledActions']==[] and 'target path guards also fail' in rows_by_id['T02']['condition'],'empty pool fixture must state both path conditions')
require(all(rows_by_id[i]['expectedState']=='loading' and rows_by_id[i]['requiredError'] is None for i in ('T07','T15')),'normal loading or stale response must not raise a user-visible error')
require(rows_by_id['T06']['expectedState']=='invalid' and rows_by_id['T06']['requiredError']=='SNAPSHOT_IDENTITY_MISMATCH','current snapshot mismatch must remain blocked')
require(all(any(r['id']==i and r['screen']=='ENTRY_CONFIRM' and r['expectedState']==s for r in matrix['rows']) for i,s in [('T22','invalid'),('T23','invalid'),('T24','success')]),'missing transaction-level candidate/retry test specifications')
# Candidate definitions only, not executed gameplay.
qa=read('03-GAMEPLAY/SIMULATION_PRODUCTION/EMERGENT_QA_CASES.json')
require(qa.get('status')=='QA_PROPOSAL_NOT_EXECUTED','candidate cases cannot claim execution')
cases=qa['scenarios']
require(isinstance(cases,list) and bool(cases),'missing proposed gameplay cases')
require(all(isinstance(c,dict) and all(isinstance(c.get(k),str) and c[k].strip() for k in ('id','inputVariation','expectedInvariant')) for c in cases),'invalid gameplay candidate fields')
case_ids=[c['id'] for c in cases]
require(len(case_ids)==len(set(case_ids)),'duplicate gameplay candidate IDs')
require({'same_seed_replay','life_experience_changes_later_eligibility','ui_journal_scope_and_causality','life_stage_resume_and_open_obligation','historical_transition_pending_obligations','test_regional_context_action_difference','ui_observation_vs_preparation','ui_scene_identity_continuity','test_optional_location_overview','test_optional_action_feedback_navigation'}<=set(case_ids),'missing core gameplay regression coverage')
# Candidate stage ordering and existing evidence references; not a runtime test.
state=read('03-GAMEPLAY/SIMULATION_PRODUCTION/STATE_AND_KNOWLEDGE_CONTRACT.json')
require(state['kind']=='IMPLEMENTATION_HANDOFF_CANDIDATE_NOT_APPROVED_RUNTIME_SCHEMA','simulation schema approval boundary drift')
require(state['decisionStages']==["history_time_location_gate","actor_knowledge_projection","available_actions_gate","actor_goal_and_intent","npc_independent_intent","key_decision_interrupt_if_eligible","resolve_action_and_conflict","atomic_commit_causal_event_and_state_delta","update_knowledge_from_legal_information","revalidate_affected_intents_commitments_and_opportunities","project_visible_feedback"],'causal transaction and post-commit stage order drift')
require({'life_experience_changes_later_eligibility','life_stage_resume_and_open_obligation','life_cross_role_reciprocity','life_eligibility_loss_and_recovery','ui_journal_scope_and_causality'}<=set(case_ids),'missing continuous causal evidence case definitions')
# Check candidate semantic coverage, never execute or approve runtime.
lc=state.get('commitmentLifecycleCandidate',{})
require(lc.get('status')=='TEST_ONLY_NOT_APPROVED_RUNTIME_SCHEMA','commitment candidate scope drift')
require(set(lc.get('states',[]))=={'OPEN','FULFILLED','BREACHED'},'commitment candidate states missing')
require({'FULL_MATCHING_LEGAL_DELIVERY_AND_FULFILLMENT_COMMIT_ATOMICALLY','FULFILLED_NOT_LATER_BREACHED_BY_EXPIRY','LEGAL_REFUSAL_DISTINCT_FROM_INVALID_COMMAND'}<=set(lc.get('invariants',[])),'missing commitment lifecycle invariants')
require({'partialFulfillment','amendmentOrRelease','deadlineBoundaryOrdering','lateRemedy'}<=set(lc.get('unapprovedPolicies',[])),'unapproved commitment policy drift')
require({'commitment_delivery_lifecycle','request_refusal_vs_invalid_command','commitment_capacity','parallel_deadline_boundary_and_replan'}<=set(lc.get('caseIds',[]))<=set(case_ids),'missing commitment case references')
h=c.get('testOnlyHandoff',{})
require(h.get('status')=='TEST_ONLY_NOT_APPROVED','scene handoff candidate scope drift')
require({'sourceArtifactAndSha256','coordinateOriginAxesAndUnit','actorFootContactAndReferenceHeight','occlusionGeometryAndLayerOrder','sameSourceDialogueTransform','actualEngineCaptureAndReopenResult'}<=set(h.get('requiredSemanticInputs',[])),'missing scene handoff inputs')
require(h.get('caseId')=='scene_layout_swap_and_reopen' and h.get('caseId') in case_ids,'missing scene layout test case')
if errors:
 print('FAIL:',len(errors));print('\n'.join(' - '+s for s in errors));sys.exit(1)
print(f'PASS: {len(ids)} screen classes, {len(entry["routes"])} guarded transitions, {len(matrix["rows"])} acceptance scenarios')
print(f'PASS: {len(cases)} proposed gameplay case definitions; NOT EXECUTED; no runtime approval')
