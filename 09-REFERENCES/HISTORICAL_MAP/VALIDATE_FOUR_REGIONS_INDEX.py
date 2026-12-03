#!/usr/bin/env python3
import json, pathlib
D=pathlib.Path(__file__).resolve().parent
index=json.loads((D/'EASTERN_HAN_FOUR_REGIONS_JUNGUO_INDEX.json').read_text())
top=json.loads((D/'EASTERN_HAN_TOP_LEVEL_INDEX.json').read_text())
sources=json.loads((D/'SOURCES.json').read_text())
ents=index['entities'];groups=index['regions']
assert len(groups)==4 and len(ents)==29
assert len({x['historicalId'] for x in ents})==29
assert [x['reportedCount'] for x in groups]==[7,9,8,5]
assert sum(x['reportedCount'] for x in groups)==29
assert len({x['parentHistoricalId'] for x in ents})==4
all_parents={x['historicalId']:x for x in top['entities']}
ids={x['sourceId'] for x in sources['sources']}
for g in groups:
 assert g['historicalId'] in all_parents
 assert all_parents[g['historicalId']]['reportedCommanderyKingdomCount']==g['reportedCount']
 assert sum(e['parentHistoricalId']==g['historicalId'] for e in ents)==g['reportedCount']
for e in ents:
 assert set(e['sourceIds'])<=ids
 assert e['mapAdmission']=='SOURCE_CARD_ONLY' and e['seasonValidity']=='UNVERIFIED'
 assert all(e[k] is None for k in ('coordinates','geometryRef','seatLocation'))
 assert e['commercialGeometryClearance']=='PENDING'
assert index['seasonStartYear'] is None and index['seasonEndYear'] is None
print('PASS: 4 regions, 29 names; sources, counts, gating and unapproved geometry checked')
