#!/usr/bin/env python3
import json,pathlib
r=pathlib.Path(__file__).resolve().parent
load=lambda s:json.loads((r/s).read_text(encoding='utf-8'))
o=load('KEY_FIVE_CITIES_SITE_REVIEW.json'); src={s['sourceId'] for s in load('SOURCES.json')['sources']}
assert len(o['records'])==5 and len({v['id'] for v in o['records']})==5
assert o['seasonStartYear'] is None and o['seasonEndYear'] is None
for v in o['records']:
 assert v['sourceIds'] and set(v['sourceIds'])<=src
 assert all(v[k] is None for k in ['coordinates','geometryRef','approvedSeatPoint','preciseSiteGeometry'])
 assert v['mapAdmission']=='SOURCE_CARD_ONLY' and v['commercialGeometryClearance']=='PENDING'
 assert v['seasonValidity']=='UNVERIFIED' and v['reviewerApproval']=='PENDING'
assert len(o['hardExclusions'])==5
print('PASS: five historical city cards, source references, no fabricated geometry or season approval')
