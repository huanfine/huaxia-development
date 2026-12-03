#!/usr/bin/env python3
"""Validate modern geography reference raster and placement research contract; NOT art/historical admission."""
from pathlib import Path
from PIL import Image
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
index=json.loads((ROOT/'05-ART-ASSETS/CURRENT_ASSET_INDEX.json').read_text(encoding='utf8'))
contract=json.loads((ROOT/index['authoritativePlacementContract']).read_text(encoding='utf8'))
errors=[]
for a in index['assets']:
 p=ROOT/a['path']
 if not p.exists():errors.append('missing '+a['assetId']);continue
 with Image.open(p) as im:
  if list(im.size)!=[a['pixelWidth'],a['pixelHeight']]:errors.append('size '+a['assetId'])
  if im.mode!=a['imageMode']:errors.append('mode '+a['assetId'])
  if a['alphaIndependent'] and im.mode!='RGBA':errors.append('alpha '+a['assetId'])
 if hashlib.sha256(p.read_bytes()).hexdigest()!=a['sourceHashSha256']:errors.append('hash '+a['assetId'])
 if [a['pixelWidth'],a['pixelHeight']]!=contract['size']:errors.append('alignment '+a['assetId'])
for n in contract['regional_nodes']:
 if not (0<=n['pixel_x']<contract['size'][0] and 0<=n['pixel_y']<contract['size'][1]):errors.append('regional anchor outside canvas '+n['id'])
for n in contract['city_nodes']:
 if not (0<=n['px']<contract['size'][0] and 0<=n['py']<contract['size'][1]):errors.append('city anchor outside canvas '+n['id'])
for k in ('historicalGeometryApproved','commercialUseApproved','artAdmissionApproved','runtimeAdmissionApproved'):
 if index[k] is not False:errors.append('unapproved gate changed '+k)
if errors:print('FAIL:',*errors,sep='\n - ');sys.exit(1)
print('PASS:',len(index['assets']),'modern reference raster(s),',len(contract['regional_nodes']),'region nodes and',len(contract['city_nodes']),'city research nodes in canvas; admission gates UNAPPROVED')
