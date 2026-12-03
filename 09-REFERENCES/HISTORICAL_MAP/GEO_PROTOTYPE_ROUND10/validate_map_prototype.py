import json,sys,hashlib
from pathlib import Path
from PIL import Image
from shapely.geometry import shape
from pyproj import Transformer
D=Path(__file__).parent
v=json.loads((D/'viewports.json').read_text())
g=json.loads((D/'land_outline_MODERN_TEST_ONLY.geojson').read_text())
assert v['status']=='TEST_ONLY'
assert g['features'][0]['properties']['historicalValidity']=='MODERN_REFERENCE_ONLY'
assert len(g['features'])==1 and shape(g['features'][0]['geometry']).is_valid
fw=Transformer.from_crs('EPSG:4326','EPSG:3857',always_xy=True)
rv=Transformer.from_crs('EPSG:3857','EPSG:4326',always_xy=True)
for lon,lat in [(75,30),(102,32),(116,40),(132,23)]:
 x,y=fw.transform(lon,lat); a,b=rv.transform(x,y)
 assert abs(a-lon)<1e-8 and abs(b-lat)<1e-8
for view in v['views']:
 with Image.open(D/view['filename']) as im:assert list(im.size)==view['canvas']
 assert view['renderProjection'].endswith('_TEST_ONLY')
assert not v['historicalBoundaries'] and not v['historicalRivers'] and not v['ancientRoutes']
print('PASS: GeoJSON valid; coordinate roundtrip; two PNG dimensions; TEST_ONLY/historical guards')
