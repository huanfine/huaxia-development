#!/usr/bin/env python3
import json,pathlib
p=pathlib.Path(__file__).parent
load=lambda n:json.loads((p/n).read_text(encoding='utf-8'))
x=load('EASTERN_HAN_LIANG_BING_YOU_JIAO_JUNGUO_INDEX.json')
top=load('EASTERN_HAN_TOP_LEVEL_INDEX.json')
sources={s['sourceId'] for s in load('SOURCES.json')['sources']}
expected={'EH_LIANGZHOU':12,'EH_BINGZHOU':9,'EH_YOUZHOU':11,'EH_JIAOZHOU':7}
assert x['status']=='SOURCE_CARDS_ONLY_NOT_MAP_APPROVED'
assert x['seasonStartYear'] is None and x['seasonEndYear'] is None
assert {r['historicalId']:r['reportedCount'] for r in x['regions']}==expected
assert len(x['entities'])==39
assert len({e['historicalId'] for e in x['entities']})==39
parents={e['historicalId']:e for e in top['entities']}
for r in x['regions']:
 assert r['historicalId'] in parents
 assert parents[r['historicalId']]['reportedCommanderyKingdomCount']==r['reportedCount']
 assert r['sourceId'] in sources
 assert sum(e['parentHistoricalId']==r['historicalId'] for e in x['entities'])==r['reportedCount']
for e in x['entities']:
 assert e['sourceIds'] and set(e['sourceIds'])<=sources
 assert e['mapAdmission']=='SOURCE_CARD_ONLY' and e['seasonValidity']=='UNVERIFIED'
 assert e['timeScope']=='HHS_JUNGUOZHI_TEXTUAL_CATALOGUE_NOT_SYNC_YEAR'
 assert all(e[k] is None for k in ('coordinates','geometryRef','seatLocation'))
 assert e['commercialGeometryClearance']=='PENDING' and e['reviewerApproval']=='PENDING'
assert {e['displayName'] for e in x['entities'] if e['entityType']=='dependent_state_textual'}=={'张掖属国','张掖居延属国','辽东属国'}
other=load('EASTERN_HAN_FOUR_REGIONS_JUNGUO_INDEX.json')
other2=load('EASTERN_HAN_QING_JING_YANG_YI_JUNGUO_INDEX.json')
assert len(other['entities'])+len(other2['entities'])+len(x['entities'])+6==105
ids=[e['historicalId'] for d in (other,other2,x) for e in d['entities']]
assert len(ids)==len(set(ids))
print('PASS: 4 last regions, 39 source cards; historical catalogue total 105 incl Yuzhou six; no map admission')
