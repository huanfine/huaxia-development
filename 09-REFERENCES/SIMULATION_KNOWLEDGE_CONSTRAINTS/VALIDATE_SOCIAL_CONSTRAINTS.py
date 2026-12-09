#!/usr/bin/env python3
import json,pathlib
base=pathlib.Path(__file__).resolve().parent
root=base.parents[1]
p=json.loads((base/'SOCIAL_CONSTRAINTS.json').read_text())
q=json.loads((base/'METAMORPHIC_QA.json').read_text())
ids=[e['constraintId'] for e in p['entries']]
assert len(ids)==len(set(ids))==12
assert len(q['cases'])==12
assert len(set(x['testId'] for x in q['cases']))==12
for e in p['entries']:
 assert e['historicalFact'] is False
 assert e['status']=='IMPLEMENTATION_HANDOFF_CANDIDATE'
 assert not set(e['legalEffects']) & set(e['illegalEffects'])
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
 if not scope_match: return 'SCOPE_UNVERIFIED'
 if stage not in ('request','implementation'): raise ValueError('unknown stage')
 required=sample['requestRequiredConditions'] if stage=='request' else sample['designRequiredConditions']
 missing=[c for c in required if conditions.get(c) is not True]
 return 'CONDITIONS_UNMET' if missing else 'TEST_OPPORTUNITY_ONLY'
for s in samples:
 assert s['sourceId'] in sources and s['semanticId'] in ids
 assert s['reviewStatus']=='NOT_ADMITTED_FOR_SIMULATION_RUNTIME' and not s['productionEffects']
 assert s['licenseState']==sources[s['sourceId']]['licenseState']
 assert s['reviewer'] is None and s['seasonValidity']=='UNVERIFIED'
 assert set(s['requestRequiredConditions']).isdisjoint(s['postResponseRequiredConditions'])
 assert set(s['requestRequiredConditions']+s['postResponseRequiredConditions'])==set(s['designRequiredConditions'])
 request={k:True for k in s['requestRequiredConditions']}
 assert evaluate(s,request,test_mode=True,scope_match=True,stage='request')=='TEST_OPPORTUNITY_ONLY';checks+=1
 for k in s['postResponseRequiredConditions']:
  assert evaluate(s,{**request,k:False},test_mode=True,scope_match=True,stage='request')=='TEST_OPPORTUNITY_ONLY';checks+=1
  assert evaluate(s,{**request,k:False},test_mode=True,scope_match=True)=='CONDITIONS_UNMET';checks+=1
 c={k:True for k in s['designRequiredConditions']}
 assert evaluate(s,c,test_mode=True,scope_match=True)=='TEST_OPPORTUNITY_ONLY';checks+=1
 assert evaluate(s,c,test_mode=False,scope_match=True)=='NOT_ADMITTED';checks+=1
 assert evaluate(s,c,test_mode=True,scope_match=False)=='SCOPE_UNVERIFIED';checks+=1
 for k in c:
  assert evaluate(s,{**c,k:False},test_mode=True,scope_match=True)=='CONDITIONS_UNMET';checks+=1
  assert evaluate(s,{a:v for a,v in c.items() if a!=k},test_mode=True,scope_match=True)=='CONDITIONS_UNMET';checks+=1
print('HISTORICAL_SOCIAL_SAMPLE_FIXTURE_PASS:',len(samples),'samples;',checks,'asserted outcomes; NOT_RUNTIME_APPROVAL')
