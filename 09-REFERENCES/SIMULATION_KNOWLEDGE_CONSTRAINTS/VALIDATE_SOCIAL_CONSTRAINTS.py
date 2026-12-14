#!/usr/bin/env python3
import json,pathlib
base=pathlib.Path(__file__).resolve().parent
root=base.parents[1]
p=json.loads((base/'SOCIAL_CONSTRAINTS.json').read_text())
q=json.loads((base/'METAMORPHIC_QA.json').read_text())
assert p['packageKind']=='SOCIAL_SIMULATION_CONSTRAINT_CANDIDATE_NOT_APPROVED_HISTORY'
assert q['kind']=='CANDIDATE_QA_NOT_EXECUTED'
assert all(x['status']=='QA_CANDIDATE' and x['approval']=='PENDING' for x in q['cases'])
assert p['evaluationOrderRef']=='03-GAMEPLAY/SIMULATION_PRODUCTION/STATE_AND_KNOWLEDGE_CONTRACT.json#/decisionStages'
assert 'evaluationOrder' not in p
state=json.loads((root/'03-GAMEPLAY/SIMULATION_PRODUCTION/STATE_AND_KNOWLEDGE_CONTRACT.json').read_text())
assert state['kind']=='IMPLEMENTATION_HANDOFF_CANDIDATE_NOT_APPROVED_RUNTIME_SCHEMA'
assert state['decisionStages'][-4:]==['atomic_commit_causal_event_and_state_delta','update_knowledge_from_legal_information','revalidate_affected_intents_commitments_and_opportunities','project_visible_feedback']
ids=[e['constraintId'] for e in p['entries']]
assert len(ids)==len(set(ids))==12
assert len(q['cases'])==12
assert len(set(x['testId'] for x in q['cases']))==12
for e in p['entries']:
 assert e['historicalFact'] is False
 assert e['status']=='IMPLEMENTATION_HANDOFF_CANDIDATE'
 assert not set(e['legalEffects']) & set(e['illegalEffects'])
 assert {'AUTHOR_PLOT','CREATE_CANONICAL_HISTORY','WRITE_CANONICAL_FAMILY','GRANT_SETTLEMENT'}<=set(e['illegalEffects'])
 assert set(e['legalEffects'])<={'FILTER_ACTIONS','FILTER_KNOWLEDGE','VALIDATE_EVENT'}
 for ref in e['sourceRefs']: assert (root/ref).is_file(),ref
 if e['needsHistoricalEvidence']: assert e['evidenceBindingStatus']=='UNBOUND'
print('SOCIAL_CONSTRAINTS_SCHEMA_PASS; NOT_RUNTIME_QA')

# Data-driven eligibility fixture, not production engine or historical approval.
samples=p['historicalRuleSamples']
sources={s['sourceId']:s for s in json.loads((root/'09-REFERENCES/HISTORICAL_MAP/SOURCES.json').read_text())['sources']}
assert len(samples)==len({s['sampleId'] for s in samples})==11
assert {s['sampleId'] for s in samples}=={f'HS-{i:02d}' for i in range(1,12)}
checks=0
def evaluate(sample,conditions,*,test_mode,scope_match,stage='implementation'):
 if not test_mode or sample['usage']!='TEST_ONLY': return 'NOT_ADMITTED'
 # None means missing scope evidence; False means a known, inapplicable scope.
 if scope_match is None: return 'SCOPE_UNVERIFIED'
 if scope_match is False: return 'SCOPE_MISMATCH'
 if scope_match is not True: raise ValueError('invalid scope evidence')
 if stage not in ('request','implementation'): raise ValueError('unknown stage')
 required=sample['requestRequiredConditions'] if stage=='request' else sample['designRequiredConditions']
 missing=[c for c in required if conditions.get(c) is not True]
 return 'CONDITIONS_UNMET' if missing else 'TEST_OPPORTUNITY_ONLY'
for s in samples:
 assert s['sourceId'] in sources and s['semanticId'] in ids
 assert s['reviewStatus']=='NOT_ADMITTED_FOR_SIMULATION_RUNTIME' and not s['productionEffects']
 assert s['usage']=='TEST_ONLY' and s['scopeApprovalRequired'] is True
 for field in ('requestRequiredConditions','postResponseRequiredConditions','designRequiredConditions'):
  values=s[field]
  assert isinstance(values,list) and all(isinstance(k,str) and k.strip() for k in values)
  assert len(values)==len(set(values))
 assert s['requestRequiredConditions'] and s['designRequiredConditions']
 assert s['licenseState']==sources[s['sourceId']]['licenseState']
 assert s['reviewer'] is None and s['seasonValidity']=='UNVERIFIED'
 assert set(s['requestRequiredConditions']).isdisjoint(s['postResponseRequiredConditions'])
 assert set(s['requestRequiredConditions']+s['postResponseRequiredConditions'])==set(s['designRequiredConditions'])
 request={k:True for k in s['requestRequiredConditions']}
 assert evaluate(s,request,test_mode=True,scope_match=True,stage='request')=='TEST_OPPORTUNITY_ONLY';checks+=1
 # Reject missing or false request-stage prerequisites independently of response conditions.
 assert evaluate(s,request,test_mode=False,scope_match=True,stage='request')=='NOT_ADMITTED';checks+=1
 for k in request:
  assert evaluate(s,{**request,k:False},test_mode=True,scope_match=True,stage='request')=='CONDITIONS_UNMET';checks+=1
  assert evaluate(s,{a:v for a,v in request.items() if a!=k},test_mode=True,scope_match=True,stage='request')=='CONDITIONS_UNMET';checks+=1
 for k in s['postResponseRequiredConditions']:
  assert evaluate(s,{**request,k:False},test_mode=True,scope_match=True,stage='request')=='TEST_OPPORTUNITY_ONLY';checks+=1
  assert evaluate(s,{**request,k:False},test_mode=True,scope_match=True)=='CONDITIONS_UNMET';checks+=1
 c={k:True for k in s['designRequiredConditions']}
 assert evaluate(s,c,test_mode=True,scope_match=True)=='TEST_OPPORTUNITY_ONLY';checks+=1
 assert evaluate(s,c,test_mode=False,scope_match=True)=='NOT_ADMITTED';checks+=1
 for stage in ('request','implementation'):
  assert evaluate(s,c,test_mode=True,scope_match=None,stage=stage)=='SCOPE_UNVERIFIED';checks+=1
  assert evaluate(s,c,test_mode=True,scope_match=False,stage=stage)=='SCOPE_MISMATCH';checks+=1
  assert evaluate(s,c,test_mode=False,scope_match=None,stage=stage)=='NOT_ADMITTED';checks+=1
  assert evaluate(s,c,test_mode=False,scope_match=False,stage=stage)=='NOT_ADMITTED';checks+=1
 for k in c:
  assert evaluate(s,{**c,k:False},test_mode=True,scope_match=True)=='CONDITIONS_UNMET';checks+=1
  assert evaluate(s,{a:v for a,v in c.items() if a!=k},test_mode=True,scope_match=True)=='CONDITIONS_UNMET';checks+=1
print('HISTORICAL_SOCIAL_SAMPLE_FIXTURE_PASS:',len(samples),'samples;',checks,'asserted outcomes; NOT_RUNTIME_APPROVAL')
