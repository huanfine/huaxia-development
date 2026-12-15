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
# Lifecycle route candidate: validate exact case coverage and non-mutating projections.
lr=registry.get('lifecycleRouteCandidate',{})
require(lr.get('status')=='TEST_ONLY_PROPOSED_NOT_APPROVED' and lr.get('scope')=='SINGLE_CURRENT_RUN','lifecycle candidate scope drift')
require(lr.get('rules')=={'navigationMutatesBusinessState':False,'manualNaturalEndAllowed':False,'abandonCommandEnabled':False,'entryRequiresAuthoritativeRelease':True,'restoreUsesOriginalIdentity':True,'automaticAdvanceOnRestore':False},'lifecycle authority or side-effect boundary drift')
expected_lifecycle={
 'BOOT_UNRESOLVED':('SPLASH','BLOCK_RECOVERY'),
 'BOOT_NO_FAMILY_CONFIRMED':('ERA_INTRO','FIRST_FOUNDING_ONLY'),
 'BOOT_FAMILY_NO_CURRENT_RUN':('FAMILY_HOME','READ_FAMILY'),
 'BOOT_ENTRY_COMMIT_UNKNOWN':('SPLASH','RECOVER_ORIGINAL_ENTRY'),
 'BOOT_ACTIVE':('SITUATION_2D','RESTORE_ORIGINAL_RUN'),
 'BOOT_PAUSED':('SITUATION_2D','RESTORE_WITHOUT_RESUME_COMMAND'),
 'BOOT_PENDING_DECISION':('SITUATION_2D','RESTORE_SAME_DECISION'),
 'BOOT_NATURAL_ENDED':('RUN_END','READ_END_FACTS'),
 'BOOT_SETTLEMENT_PENDING':('RUN_END','RECOVER_ORIGINAL_SETTLEMENT'),
 'BOOT_SETTLED_RELEASE_CONFIRMED':('FAMILY_HOME','READ_CURRENT_FAMILY'),
 'BOOT_SETTLED_RELEASE_UNKNOWN':('RUN_END','RECOVER_ORIGINAL_SETTLEMENT'),
 'BOOT_ABANDONED_RELEASE_CONFIRMED':('FAMILY_HOME','READ_CURRENT_FAMILY'),
 'BOOT_ABANDONED_RELEASE_UNKNOWN':('FAMILY_HOME','BLOCK_NEW_ENTRY'),
 'BOOT_MULTIPLE_OR_INCONSISTENT_RUNS':('SPLASH','BLOCK_RECOVERY'),
 'RUN_BACK_TO_FAMILY':('FAMILY_HOME','NAVIGATION_ONLY_KEEP_RUN'),
 'FAMILY_RESUME_ACTIVE':('SITUATION_2D','RESTORE_ORIGINAL_RUN'),
 'FAMILY_RESUME_PAUSED':('SITUATION_2D','RESTORE_WITHOUT_RESUME_COMMAND'),
 'FAMILY_RESUME_PENDING_DECISION':('SITUATION_2D','RESTORE_SAME_DECISION'),
 'FAMILY_REVIEW_UNSETTLED_END':('RUN_END','RECOVER_ORIGINAL_SETTLEMENT'),
 'RUN_NATURAL_END_COMMITTED':('RUN_END','READ_END_FACTS'),
 'RUN_END_RETURN':('FAMILY_HOME','NAVIGATION_ONLY_KEEP_RUN'),
 'ENTRY_CURRENT_RUN_OCCUPIED':('FAMILY_HOME','BLOCK_NEW_ENTRY'),
 'ENTRY_RELEASE_CONFIRMED':('RUN_ENTRY_CHOICE','REVALIDATE_NEW_ENTRY'),
 'ABANDON_REQUEST_UNAPPROVED':('SITUATION_2D','BLOCK_DECISION'),
 'RECOVERY_AUTH_OR_VERSION_FAILURE':('SPLASH','BLOCK_RECOVERY'),
}
route_cases=lr.get('cases',[])
require(len(route_cases)==len(expected_lifecycle) and len({x['caseId'] for x in route_cases})==len(route_cases),'duplicate or missing lifecycle cases')
require({x['caseId']:(x['target'],x['effect']) for x in route_cases}==expected_lifecycle,'lifecycle route projection drift')
require(all(x['target'] in ids for x in route_cases),'lifecycle target not registered')
require(next(x for x in registry['screens'] if x['screenId']=='SPLASH')['next']==['ERA_INTRO'],'candidate must not replace formal startup routes')
require(all('RUN_END' not in x['next'] for x in registry['screens']),'natural end must not be an ordinary navigation route')
# First playable evidence selection reuses existing cases and pages; it is not execution.
focus=qa.get('firstPlayableEvidenceFocus',{})
require(focus.get('status')=='TEST_ONLY_REVIEW_FOCUS_NOT_NEW_APPROVAL','first playable focus approval scope drift')
fg=focus.get('groups',[])
require([g['goal'] for g in fg]==['PERSON_DIFFERENCE','AUTONOMOUS_LIFE','PLAYER_INTERVENTION','SOCIAL_CAUSALITY','FAMILY_RETURN'],'first playable focus coverage/order drift')
require(all(g.get('cases') and set(g['cases'])<=set(case_ids) and len(g['cases'])==len(set(g['cases'])) and g.get('screens') and set(g['screens'])<=ids and g.get('proof') for g in fg),'unknown or incomplete first playable evidence reference')
require({'growth_first_grant','growth_retry','growth_repeat_qualification','family_run_snapshot_isolation'}<=set(fg[-1]['cases']) if fg else False,'family feedback evidence missing')
require(focus.get('executionRules')=={'existingCaseIdsOnly':True,'sharedEngineOnly':True,'actualRuntimeEvidenceRequiredForExperience':True,'approvedTestPolicyAuthority':'V3-TEST-LIFECYCLE-COOP-01','unapprovedParametersBlocked':True,'noNewProductionTasks':True,'publicRankingDisabled':True},'first playable execution boundary drift')
if errors:
 print('FAIL:',len(errors));print('\n'.join(' - '+s for s in errors));sys.exit(1)
print(f'PASS: {len(ids)} screen classes, {len(entry["routes"])} guarded transitions, {len(matrix["rows"])} acceptance scenarios')
print(f'PASS: {len(cases)} proposed gameplay case definitions; NOT EXECUTED; no runtime approval')
print('PASS: 25 lifecycle route candidate cases; no runtime execution or product approval')
print('PASS: five first-playable evidence groups mapped to existing cases; no gameplay execution')
