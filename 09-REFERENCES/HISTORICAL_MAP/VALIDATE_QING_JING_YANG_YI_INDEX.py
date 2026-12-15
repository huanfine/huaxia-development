#!/usr/bin/env python3
"""Validate the additional four-region HHS historical source cards only."""
import json, pathlib
p=pathlib.Path(__file__).parent
x=json.loads((p/'EASTERN_HAN_QING_JING_YANG_YI_JUNGUO_INDEX.json').read_text(encoding='utf-8'))
top=json.loads((p/'EASTERN_HAN_TOP_LEVEL_INDEX.json').read_text(encoding='utf-8'))
src=json.loads((p/'SOURCES.json').read_text(encoding='utf-8'))
region_ids={e['historicalId'] for e in top['entities']}
source_ids={s['sourceId'] for s in src['sources']}
assert x['status']=='SOURCE_CARDS_ONLY_NOT_MAP_APPROVED'
assert x['seasonStartYear'] is None and x['seasonEndYear'] is None
assert {r['historicalId']:r['reportedCount'] for r in x['regions']}=={'EH_QINGZHOU':6,'EH_JINGZHOU':7,'EH_YANGZHOU':6,'EH_YIZHOU':12}
assert len(x['entities'])==31
assert len({e['historicalId'] for e in x['entities']})==31
for r in x['regions']:
 assert r['historicalId'] in region_ids and r['sourceId'] in source_ids
 assert sum(e['parentHistoricalId']==r['historicalId'] for e in x['entities'])==r['reportedCount']
for e in x['entities']:
 assert set(e['sourceIds'])<=source_ids
 assert e['mapAdmission']=='SOURCE_CARD_ONLY' and e['seasonValidity']=='UNVERIFIED'
 assert all(e[k] is None for k in ('coordinates','geometryRef','seatLocation'))
 assert e['commercialGeometryClearance']=='PENDING' and e['reviewerApproval']=='PENDING'
assert next(e for e in x['entities'] if e['historicalId']=='EH_YI_J08')['displayName']=='益州郡'
assert 'EH_YIZHOU'!= 'EH_YI_J08'
assert {e['displayName'] for e in x['entities'] if e['entityType']=='dependent_state_textual'}=={'广汉属国','蜀郡属国','犍为属国'}
print('PASS: 4 regions, 31 named source cards; no unauthorized geography or production admission')
