#!/usr/bin/env python3
import json,pathlib,sys
D=pathlib.Path(__file__).resolve().parent
s=json.loads((D/'EASTERN_HAN_YUZHOU_SAMPLE.json').read_text(encoding='utf-8'))
refs=json.loads((D/'SOURCES.json').read_text(encoding='utf-8'))
ev=json.loads((D/'NAME_EVENTS.json').read_text(encoding='utf-8'))
entities=s['entities']; ids=[e['historicalId'] for e in entities]
assert len(ids)==len(set(ids))
assert len(entities)==24,(len(entities),'expect 1 province + 6 commandery/kingdom + 17 counties')
assert sum(e['entityType']=='commandery_or_kingdom' for e in entities)==6
assert sum(e['entityType']=='county_or_city' for e in entities)==17
assert all(e['mapAdmission']=='SOURCE_CARD_ONLY' for e in entities)
assert all(e['coordinates'] is None and e['geometryRef'] is None for e in entities)
assert all(e['seasonValidity']=='UNVERIFIED' for e in entities)
assert s['seasonStartYear'] is None and s['seasonEndYear'] is None
source_ids={x['sourceId'] for x in refs['sources']}
assert all(set(e['sourceIds'])<=source_ids for e in entities)
assert all(e['parentHistoricalId'] in ('',*ids) for e in entities)
assert next(x for x in ev['events'] if x['eventId']=='XU_RENAME_221')['yearCE']==221
assert next(x for x in ev['events'] if x['eventId']=='YINGCHUAN_COUNTY_SUI_583')['yearCE']==583
assert next(x for x in refs['sources'] if x['sourceId']=='CHGIS_V6_LICENSE')['licenseState']=='NON_COMMERCIAL_NO_REDISTRIBUTION'
print('PASS: 24 source-only entities (1+6+17), provenance, null geometries, temporal caveats, commercial-license guard')
