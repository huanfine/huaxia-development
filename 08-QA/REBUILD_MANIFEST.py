from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parents[1];m=r/'MANIFEST.json'
sync=r/'05-ART-ASSETS/RESOURCE_SYNC_INDEX.json';s=json.loads(sync.read_text(encoding='utf8'))
for a in s['files']:
 b=(r/a['path']).read_bytes();a.update(sizeBytes=len(b),sha256=hashlib.sha256(b).hexdigest())
sync.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
items=[]
for p in sorted(r.rglob('*')):
 if p.is_file() and p!=m:
  b=p.read_bytes();items.append({'path':p.relative_to(r).as_posix(),'sizeBytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
m.write_text(json.dumps({'files':items},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('manifest:',len(items),'files; no approval changed')
