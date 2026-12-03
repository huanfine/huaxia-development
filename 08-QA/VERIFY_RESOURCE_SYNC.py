from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parents[1]
def load(p):return json.loads((r/p).read_text(encoding='utf8'))
def verify(x,path):
 b=(r/path).read_bytes();assert len(b)==x['sizeBytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],path
s=load('05-ART-ASSETS/RESOURCE_SYNC_INDEX.json');e=load('05-ART-ASSETS/ASSET_REVIEW_EXTERNAL.json')
assert not s['productionApprovedAssets'] and not e['productionApprovedAssets'] and not e['aliases']
for a in s['files']:verify(a,a['path']);assert a['path'].startswith('05-ART-ASSETS/')
for a in e['reviewFiles']:verify(a,a['storagePath']);assert a['path']==a['storagePath'] and a['path'].startswith('11-REVIEW-ASSETS/')
actual={p.relative_to(r).as_posix() for p in (r/'11-REVIEW-ASSETS').rglob('*') if p.is_file()}
assert actual=={a['storagePath'] for a in e['reviewFiles']}
assert load('13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json')['assets']==[]
assert {p.name for p in (r/'13-RUNTIME-ASSETS').iterdir() if p.is_file()}=={'RUNTIME_ASSET_MANIFEST.json'}
assert not (r/'14-HISTORICAL-ARCHIVE').exists() and not (r/'12-TEST-ASSETS').exists()
print('PASS: actual reference files',len(e['reviewFiles']),'research resource files',len(s['files']),'runtime assets 0')
