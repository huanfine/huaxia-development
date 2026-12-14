#!/usr/bin/env python3
"""Static geographic admission checks, NOT geographic accuracy certification."""
import json, pathlib
base=pathlib.Path(__file__).resolve().parent
src=json.loads((base/'SOURCES.json').read_text())
ids={x['sourceId'] for x in src['sources']}
reg=json.loads((base/'GEO_SOURCE_AND_LAYER_REGISTRY.json').read_text())
assert reg['seasonStartYear'] is None and reg['seasonEndYear'] is None
assert reg['releaseGate']['productionMapAllowed'] is False
for x in reg['dataFamilies']:
 assert set(x['sourceIds']).issubset(ids),x['layerId']
 assert x['mapStatus']!='MAP_ANCHORED'
 assert x['historicalValidity']!='HISTORICALLY_VERIFIED'
assert len({x['layerId'] for x in reg['dataFamilies']})==len(reg['dataFamilies'])
def check_geom(g):
 assert g['type'] in ('Point','LineString','Polygon','MultiPoint','MultiLineString','MultiPolygon')
 def walk(v):
  if len(v)>=2 and all(isinstance(t,(int,float)) for t in v[:2]):
   assert -180<=v[0]<=180 and -90<=v[1]<=90
  else:
   for item in v: walk(item)
 walk(g['coordinates'])
for fn in ('WORLD_HISTORICAL_FEATURES_PENDING.geojson','GEO_QA_SYNTHETIC_TEST_ONLY.geojson'):
 o=json.loads((base/fn).read_text());assert o['type']=='FeatureCollection'
 assert o['productionStatus']!='PRODUCTION_APPROVED'
 for f in o['features']:
  check_geom(f['geometry']);p=f['properties'];assert p['sourceId'] in ids
  assert p['geometryStatus']!='MAP_ANCHORED'
  assert p['historicalValidity']!='HISTORICALLY_VERIFIED'
assert not json.loads((base/'WORLD_HISTORICAL_FEATURES_PENDING.geojson').read_text())['features']
print('PASS: sources, license gates, CRS geometry fixture, empty historical production geometry')

# Candidate input controls are not historical or commercial approval.
p=reg['productionInputProposal']
assert p['status']=='PROPOSED_NOT_APPROVED'
assert p['approvedGeometryBindings']==[]
assert not p['modernReferenceMayBecomeHistorical'] and not p['syntheticFixturesRuntimeAllowed']
assert p['missingHistoricalLayer']=='BLOCK_PRODUCTION_LAYER_DO_NOT_INVENT'
assert {'sha256','crs','timeScope','usageLicenseEvidence','reviewRef'}<=set(p['requiredLayerEvidence'])
print('PASS: proposed geometry input controls; production geometry remains blocked')

# Cross-check the current research-only art handoff against its authoritative source cards.
# These checks pin the existing unapproved state; a future approved change requires explicit review.
handoff=json.loads((base/'HISTORICAL_TO_ART_GATE.json').read_text())
cities=json.loads((base/'KEY_FIVE_CITIES_SITE_REVIEW.json').read_text())['records']
relations=json.loads((base/'FIVE_CITY_CONNECTIVITY_RESEARCH.json').read_text())['records']
def by_id(rows):
 out={row['id']:row for row in rows}
 assert len(out)==len(rows),'duplicate handoff/source ID'
 return out
assert handoff['status']=='RESEARCH_TO_ART_HANDOFF_CANDIDATE'
assert handoff['seasonStartYear'] is None and handoff['seasonEndYear'] is None
for filename in handoff['basisFiles']:
 assert (base/filename).is_file(),filename
assert all(reg['releaseGate'][k] is False for k in (
 'historicalChronologyApproved','historicalGeometryReviewed',
 'commercialClearanceComplete','visualStyleApproved','productionMapAllowed'))
assert all(handoff['reviewGates'][k]=='BLOCKED' for k in (
 'historicallyLocatedMap','historicalWorldMapRelease','gameplayMapLocations'))
layers=by_id(handoff['visualLayers'])
reference_layers={'ART_PAPER_AND_INK','ART_TERRAIN_MOOD','REFERENCE_MODERN_LAND'}
historical_layers={'HISTORICAL_RIVER_GEOMETRY','HISTORICAL_CITY_POINT',
 'HISTORICAL_ADMIN_BOUNDARY','HISTORICAL_ROUTE_GEOMETRY'}
assert set(layers)==reference_layers|historical_layers
for key in reference_layers:
 assert layers[key]['allowed'] is True and layers[key]['historicalClaim'] is False,key
for key in historical_layers:
 assert layers[key]['allowed'] is False and layers[key]['missing'],key
city_cards=by_id(cities);city_handoff=by_id(handoff['fiveCities'])
assert city_cards.keys()==city_handoff.keys()
for key,card in city_cards.items():
 row=city_handoff[key]
 assert card['mapAdmission']=='SOURCE_CARD_ONLY' and card['seasonValidity']=='UNVERIFIED',key
 assert row['name']==card['name'] and row['archaeologicalArea']==card['modern'],key
 assert set(row['sourceIds'])==set(card['sourceIds']) and set(row['sourceIds'])<=ids,key
 assert row['status']=='REGION_REFERENCE_ONLY' and row['exactPoint'] is None and row['drawnCityWall'] is False,key
relation_cards=by_id(relations);relation_handoff=by_id(handoff['relationships'])
assert relation_cards.keys()==relation_handoff.keys()
for key,card in relation_cards.items():
 row=relation_handoff[key]
 assert card['mapStatus']=='SOURCE_CARD_ONLY' and card['seasonTimeValidity']=='UNVERIFIED',key
 assert row['description']==card['name'],key
 assert set(row['sourceIds'])==set(card['sourceIds']) and set(row['sourceIds'])<=ids,key
 assert row['status']=='HISTORICAL_DESCRIPTION_ONLY' and row['renderGeometry'] is None,key
print('PASS: research-to-art handoff matches five city and four relation cards; historical production layers remain blocked')
