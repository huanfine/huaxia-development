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
