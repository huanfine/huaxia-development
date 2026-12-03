#!/usr/bin/env python3
import json, pathlib
D=pathlib.Path(__file__).resolve().parent
idx=json.loads((D/'EASTERN_HAN_TOP_LEVEL_INDEX.json').read_text())
sources=json.loads((D/'SOURCES.json').read_text())
events=json.loads((D/'NAME_EVENTS.json').read_text())
yuzhou=json.loads((D/'EASTERN_HAN_YUZHOU_SAMPLE.json').read_text())
E=idx['entities']
assert len(E)==13 and len({x['historicalId'] for x in E})==13
assert sum(x['entityType']=='inspectorate' for x in E)==12
assert sum(x['reportedCommanderyKingdomCount'] for x in E if x['entityType']=='inspectorate')==98
assert next(x for x in E if x['entityType']=='sili_commandant_district')['reportedCommanderyKingdomCount']==7
assert sum(x['reportedCommanderyKingdomCount'] for x in E)==105
assert next(x for x in E if x['historicalId']=='EH_YUZHOU')['reportedCommanderyKingdomCount']==6
assert next(x for x in yuzhou['entities'] if x['historicalId']=='EH_YUZHOU')['displayName']=='豫州刺史部'
assert all(x['mapAdmission']=='SOURCE_CARD_ONLY' and x['seasonValidity']=='UNVERIFIED' for x in E)
assert all(x['coordinates'] is None and x['geometryRef'] is None and x['seatLocation'] is None for x in E)
assert idx['seasonStartYear'] is None and idx['seasonEndYear'] is None
ids={x['sourceId'] for x in sources['sources']}
assert all(set(x['sourceIds'])<=ids for x in E)
assert next(x for x in events['events'] if x['eventId']=='JIANAN_18_NINE_PROVINCES_REORGANIZATION_RECORDED')['worldMapEffect']=='NO_AUTOMATIC_MAP_MUTATION'
assert next(x for x in sources['sources'] if x['sourceId']=='CHGIS_V6_LICENSE')['licenseState']=='NON_COMMERCIAL_NO_REDISTRIBUTION'
print('PASS: 13 institutional top-level entries; 12 inspectorates=98, Sili=7; 213 event blocked; null geometry and license gate')
