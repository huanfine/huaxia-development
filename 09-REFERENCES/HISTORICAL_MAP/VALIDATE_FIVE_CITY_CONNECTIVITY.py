#!/usr/bin/env python3
"""五城交通与自然地理研究卡静态检查；非历史真伪/地图验收。"""
import json
from pathlib import Path
root=Path(__file__).resolve().parent
x=json.loads((root/'FIVE_CITY_CONNECTIVITY_RESEARCH.json').read_text())
src=json.loads((root/'SOURCES.json').read_text())
site=json.loads((root/'KEY_FIVE_CITIES_SITE_REVIEW.json').read_text())
source_ids={s['sourceId'] for s in src['sources']}
place_ids={s['id'] for s in site['records']}
assert len(x['records'])==4
assert len({r['id'] for r in x['records']})==len(x['records'])
assert x['seasonStartYear'] is None and x['seasonEndYear'] is None
for r in x['records']:
 assert r['mapStatus']=='SOURCE_CARD_ONLY'
 assert r['commercialGeometryClearance']=='PENDING'
 assert set(r['sourceIds']).issubset(source_ids)
 assert set(r['placeIds']).issubset(place_ids)
 assert r['seasonTimeValidity']=='UNVERIFIED'
 assert not any(k.lower().endswith('geometry') and v is not None for k,v in r.items())
 assert not any(k in r and r[k] is not None for k in ('routeWaypoints','distanceKm','travelTimeDays'))
for q in x['unverifiedRouteQuestions']:
 assert set(q['placeIds']).issubset(place_ids)
 assert q['status']=='NO_VERIFIED_ROUTE_GEOMETRY'
print('PASS: 4 geography research relations; no map-ready geometry; sources valid; chronology pending')
