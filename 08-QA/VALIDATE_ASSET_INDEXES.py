#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def verify(path,digest,size=None):
 p=R/path; assert p.is_file(),('missing',path); b=p.read_bytes(); assert hashlib.sha256(b).hexdigest()==digest,('hash',path)
 if size is not None: assert len(b)==size,('size',path)
manifest=read('MANIFEST.json')['files']; files={x['path']:x for x in manifest}; assert len(files)==len(manifest)
e=read('05-ART-ASSETS/ASSET_REVIEW_EXTERNAL.json'); assert e['productionApprovedAssets']==[] and e['aliases']==[]
review={x['path']:x for x in e['reviewFiles']}; assert len(review)==len(e['reviewFiles'])
for path,x in review.items():
 assert path==x['storagePath'] and path in files; verify(path,x['sha256'],x['sizeBytes'])
cat=read('05-ART-ASSETS/ASSET_CATALOG.json')['assets']; assert len({x['assetId'] for x in cat})==len(cat) and len({x['path'] for x in cat})==len(cat)
for a in cat:
 assert a['approvalStatus']=='REFERENCE_ONLY' and a['readyForProduction'] is False and a['path'] in review
 verify(a['path'],a['sha256']); assert a['sha256']==review[a['path']]['sha256']
assert {a['path'] for a in cat}==set(review)
# Actual distinct references, no duplicate user-style alias.
assert len({a['sha256'] for a in cat})==len(cat)
mapidx=read('05-ART-ASSETS/CURRENT_ASSET_INDEX.json')
for k in ('historicalGeometryApproved','commercialUseApproved','artAdmissionApproved','runtimeAdmissionApproved'):assert mapidx[k] is False
for a in mapidx['assets']:
 assert a['approvalStatus']=='MODERN_REFERENCE_ONLY' and a['licenseStatus']=='NOT_APPROVED_FOR_PRODUCTION'; verify(a['path'],a['sourceHashSha256'])
sync=read('05-ART-ASSETS/RESOURCE_SYNC_INDEX.json'); assert sync['productionApprovedAssets']==[]
assert len({x['path'] for x in sync['files']})==len(sync['files'])
for a in sync['files']:
 assert a['path'] in files and a['path'] not in review; verify(a['path'],a['sha256'],a['sizeBytes']); assert a['sha256']==files[a['path']]['sha256']
assert {a['path'] for a in sync['files']}=={a['path'] for a in mapidx['assets']}|{mapidx['authoritativePlacementContract']}
# Runtime admission is owned by VERIFY_RESOURCE_SYNC.py; do not duplicate its state policy.
import subprocess,sys
subprocess.run([sys.executable,'-B',str(R/'08-QA/VERIFY_RESOURCE_SYNC.py')],check=True)
print('PASS: canonical reference catalog, modern geography, resource sync and manifest')
