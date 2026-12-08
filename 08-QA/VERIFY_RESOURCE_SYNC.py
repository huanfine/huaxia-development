from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parents[1]
def load(p):return json.loads((r/p).read_text(encoding='utf8'))
def verify(x,path):
 p=r/path
 assert not Path(path).is_absolute() and '..' not in Path(path).parts and p.relative_to(r).as_posix()==path
 assert p.resolve().is_relative_to(r.resolve()) and not any(q.is_symlink() for q in [p,*p.parents] if q!=r and q.is_relative_to(r))
 b=p.read_bytes();assert len(b)==x['sizeBytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],path
s=load('05-ART-ASSETS/RESOURCE_SYNC_INDEX.json');e=load('05-ART-ASSETS/ASSET_REVIEW_EXTERNAL.json')
assert not s['productionApprovedAssets'] and not e['productionApprovedAssets'] and not e['aliases']
for a in s['files']:verify(a,a['path']);assert a['path'].startswith('05-ART-ASSETS/')
for a in e['reviewFiles']:verify(a,a['storagePath']);assert a['path']==a['storagePath'] and a['path'].startswith('11-REVIEW-ASSETS/')
actual={p.relative_to(r).as_posix() for p in (r/'11-REVIEW-ASSETS').rglob('*') if p.is_file()}
assert actual=={a['storagePath'] for a in e['reviewFiles']}
# Structural admission preflight only; external approval remains independently required.
runtime=load('13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json')
assets=runtime['assets']
assert isinstance(assets,list)
assert len({a['assetId'] for a in assets})==len(assets)
assert len({a['path'] for a in assets})==len(assets)
for a in assets:
 path=a['path']
 assert path.startswith('13-RUNTIME-ASSETS/') and path!='13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json'
 verify(a,path)
 assert all(isinstance(a.get(k),str) and a[k].strip() for k in ('assetId','masterAssetRef','masterApprovalRef','licenseStatus','approvalStatus'))
 assert a['sha256'] not in {x['sha256'] for x in e['reviewFiles']+s['files']},'reference bytes cannot be runtime assets'
runtime_files={p.relative_to(r).as_posix() for p in (r/'13-RUNTIME-ASSETS').rglob('*') if p.is_file()}
assert runtime_files=={'13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json'}|{a['path'] for a in assets}
# Until the formal admission record/schema is approved, a populated whitelist is blocked.
assert runtime['status']=='BLOCKED_NO_APPROVED_ASSETS' and not assets,'runtime admission requires approved schema and independent evidence; structural preflight is not approval'
assert not (r/'14-HISTORICAL-ARCHIVE').exists() and not (r/'12-TEST-ASSETS').exists()
print('PASS: actual reference files',len(e['reviewFiles']),'research resource files',len(s['files']),'runtime assets 0')
