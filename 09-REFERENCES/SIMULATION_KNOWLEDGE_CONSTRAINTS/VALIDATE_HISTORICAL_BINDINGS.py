#!/usr/bin/env python3
import json,pathlib
root=pathlib.Path(__file__).resolve().parents[2]
base=pathlib.Path(__file__).resolve().parent
binding=json.loads((base/'HISTORICAL_CONTEXT_BINDINGS.json').read_text())
assert binding['kind']=='HISTORICAL_CONTEXT_SOURCE_BINDINGS_NOT_RUNTIME_RULES'
assert {'PREWRITTEN_PLOT','NPC_DECISION','SETTLEMENT','CANONICAL_FAMILY_WRITE'}<=set(binding['forbiddenOutputs'])
x=binding['records']
y=json.loads((root/'09-REFERENCES/HISTORICAL_MAP/EASTERN_HAN_TOP_LEVEL_INDEX.json').read_text())['entities']
z=json.loads((root/'09-REFERENCES/HISTORICAL_MAP/NAME_EVENTS.json').read_text())['events']
ids={s['sourceId'] for s in json.loads((root/'09-REFERENCES/HISTORICAL_MAP/SOURCES.json').read_text())['sources']}
assert len(x)==len(y)+len(z)
assert len(set(r['knowledgeId'] for r in x))==len(x)
for r in x:
 assert r['usage']=='RESEARCH_CONTEXT_ONLY'
 assert r['reviewStatus']=='NOT_ADMITTED_FOR_SIMULATION_RUNTIME'
 assert set(r['sourceIds'])<=ids,r['knowledgeId']
 assert (root/r['originalRecordPath']).is_file()
 assert r['seasonValidity']=='UNVERIFIED'
 assert r['sourceIds'] and len(r['sourceIds'])==len(set(r['sourceIds']))
 assert {'GRANT_OFFICE_AUTHORITY','ALTER_SIMULATION_STATES','TRIGGER_STORY'}<=set(r['blockedUses'])
for e in y:
 r=next(q for q in x if q['knowledgeId']=='HK-ADMIN-'+e['historicalId'])
 assert r['category']=='ADMINISTRATIVE_NAME_ATTESTATION'
 assert r['originalRecordPath']=='09-REFERENCES/HISTORICAL_MAP/EASTERN_HAN_TOP_LEVEL_INDEX.json'
 assert r['subjectId']==e['historicalId']
 assert r['recordedEntityType']==e['entityType']
 assert set(r['sourceIds'])==set(e['sourceIds'])
 assert r['timeScope']==e['timeScope'] and r['seasonValidity']==e['seasonValidity']
 assert {'ASSUME_SINGLE_YEAR_ADMINS','GENERATE_COUNTY_BOUNDARIES'}<=set(r['blockedUses'])
 assert r['displayName']==e['displayName']
 assert r['reportedCommanderyKingdomCount']==e.get('reportedCommanderyKingdomCount')
 assert r['evidenceStatus']==e.get('evidenceStatus')
for e in z:
 r=next(q for q in x if q['knowledgeId']=='HK-CHRON-'+e['eventId'])
 assert r['category']=='TEXT_RECORDED_CHRONOLOGY'
 assert r['originalRecordPath']=='09-REFERENCES/HISTORICAL_MAP/NAME_EVENTS.json'
 assert r['subjectId']==e.get('historicalEntityRef')
 assert r['eventKind']==e['eventType']
 assert r['evidenceStatus']==e['evidenceStatus']
 assert set(r['sourceIds'])==set(e['sourceIds'])
 assert r['timeScope']=='SOURCE_DEFINED_EVENT_YEAR_NOT_SEASON_APPROVAL'
 assert {'IMPLY_GEO_RELOCATION','APPLY_TO_ALL_RUN_YEARS'}<=set(r['blockedUses'])
 assert r['recordedYearCE']==e.get('yearCE')
 assert r['recordedNameBefore']==e.get('fromName')
 assert r['recordedNameAfter']==e.get('toName')
print('HISTORICAL_BINDINGS_SOURCE_CONSISTENCY_PASS_NOT_RUNTIME_APPROVAL:',len(x))

# Review case coverage only, not executed behavior evidence.
qa=json.loads((base/'HISTORICAL_CONTEXT_QA.json').read_text())
assert qa['kind']=='DOCUMENT_REVIEW_CASES_NOT_RUNTIME_EXECUTION'
assert len({c['id'] for c in qa['cases']})==len(qa['cases'])
assert {'C11','C12','C13','C14','C15','C16'}<={c['id'] for c in qa['cases']}
assert all(c['inputSituation'] and c['expectedGuard'] for c in qa['cases'])
assert (root/'09-REFERENCES/HISTORICAL_EVIDENCE_SCHEMA.md').is_file()
print('PASS: historical review case coverage; no historical or runtime approval')
