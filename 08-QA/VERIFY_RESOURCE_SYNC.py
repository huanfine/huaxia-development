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
# Candidate admission policy: structural checks, not authentication of approvers.
# Evidence files are outside the runtime directory and are never shipped as textures.
def text_field(v):
 return isinstance(v,str) and bool(v.strip())
def evidence(root,ref,expected):
 assert isinstance(ref,dict) and text_field(ref.get('path'))
 path=ref['path'];p=root/path
 assert path.startswith('05-ART-ASSETS/ADMISSION-EVIDENCE/') and p.suffix=='.json'
 assert not Path(path).is_absolute() and '..' not in Path(path).parts and p.relative_to(root).as_posix()==path
 assert p.resolve().is_relative_to(root.resolve()) and not any(q.is_symlink() for q in [p,*p.parents] if q!=root and q.is_relative_to(root))
 data=p.read_bytes()
 assert len(data)==ref['sizeBytes'] and hashlib.sha256(data).hexdigest()==ref['sha256'],'evidence bytes mismatch'
 record=json.loads(data)
 assert all(record.get(k)==v for k,v in expected.items()),'evidence scope mismatch'
 assert text_field(record.get('sourceRef')),'original external evidence reference required'
 return record

def validate_runtime(root,runtime,reference_hashes):
 assets=runtime['assets'];policy=runtime['admissionPolicy']
 assert isinstance(assets,list) and policy['version']==1
 assert policy['status'] in ('PROPOSED_NOT_APPROVED','APPROVED')
 if policy['status']=='PROPOSED_NOT_APPROVED':
  assert policy['approval'] is None and not assets,'candidate policy cannot admit assets'
 else:
  evidence(root,policy['approval'],{'kind':'ADMISSION_POLICY_APPROVAL','policyVersion':1,'actorRole':'product-owner','decision':'APPROVED'})
 assert runtime['status']==('APPROVED_ASSETS_PRESENT' if assets else 'BLOCKED_NO_APPROVED_ASSETS')
 assert len({a['assetId'] for a in assets})==len(assets)
 assert len({a['path'] for a in assets})==len(assets)
 for a in assets:
  path=a['path'];p=root/path
  assert path.startswith('13-RUNTIME-ASSETS/') and path!='13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json'
  assert not Path(path).is_absolute() and '..' not in Path(path).parts and p.relative_to(root).as_posix()==path
  assert p.resolve().is_relative_to(root.resolve()) and not any(q.is_symlink() for q in [p,*p.parents] if q!=root and q.is_relative_to(root))
  data=p.read_bytes()
  assert len(data)==a['sizeBytes'] and hashlib.sha256(data).hexdigest()==a['sha256']
  assert all(text_field(a.get(k)) for k in ('assetId','masterAssetRef','masterApprovalRef','producerRole'))
  assert a['producerRole'] in ('art-agent','client-agent')
  assert a['approvalStatus']=='VISUAL_APPROVED' and a['licenseStatus']=='APPROVED_FOR_PRODUCTION'
  assert a['sha256'] not in reference_hashes,'reference bytes cannot be runtime assets'
  scope={'policyVersion':1,'assetId':a['assetId'],'assetSha256':a['sha256'],'masterAssetRef':a['masterAssetRef'],'decision':'APPROVED'}
  master=evidence(root,a['masterApproval'],dict(scope,kind='MASTER_APPROVAL',actorRole='product-owner'))
  assert master['sourceRef']==a['masterApprovalRef']
  evidence(root,a['licenseEvidence'],dict(scope,kind='LICENSE_APPROVAL',actorRole='research-agent'))
  evidence(root,a['runtimeEvidence'],dict(scope,kind='RUNTIME_VALIDATION',actorRole='qa-agent'))
 runtime_files={p.relative_to(root).as_posix() for p in (root/'13-RUNTIME-ASSETS').rglob('*') if p.is_file()}
 assert runtime_files=={'13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json'}|{a['path'] for a in assets}

def self_test():
 import copy,tempfile
 with tempfile.TemporaryDirectory() as td:
  root=Path(td);rd=root/'13-RUNTIME-ASSETS';rd.mkdir()
  (rd/'RUNTIME_ASSET_MANIFEST.json').write_text('{}')
  ed=root/'05-ART-ASSETS/ADMISSION-EVIDENCE';ed.mkdir(parents=True)
  def proof(name,record):
   p=ed/(name+'.json');data=json.dumps(dict(record,sourceRef='SYNTHETIC-'+name)).encode();p.write_bytes(data)
   return {'path':p.relative_to(root).as_posix(),'sizeBytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
  empty={'status':'BLOCKED_NO_APPROVED_ASSETS','assets':[],'admissionPolicy':{'version':1,'status':'PROPOSED_NOT_APPROVED','approval':None}}
  validate_runtime(root,empty,set())
  data=b'SYNTHETIC ASSET NOT FOR PRODUCTION';p=rd/'sample.bin';p.write_bytes(data);digest=hashlib.sha256(data).hexdigest()
  scope={'policyVersion':1,'assetId':'SYNTHETIC','assetSha256':digest,'masterAssetRef':'SYNTHETIC-MASTER','decision':'APPROVED'}
  asset={'assetId':'SYNTHETIC','path':p.relative_to(root).as_posix(),'sizeBytes':len(data),'sha256':digest,'masterAssetRef':'SYNTHETIC-MASTER','masterApprovalRef':'SYNTHETIC-master','producerRole':'art-agent','approvalStatus':'VISUAL_APPROVED','licenseStatus':'APPROVED_FOR_PRODUCTION',
   'masterApproval':proof('master',dict(scope,kind='MASTER_APPROVAL',actorRole='product-owner')),
   'licenseEvidence':proof('license',dict(scope,kind='LICENSE_APPROVAL',actorRole='research-agent')),
   'runtimeEvidence':proof('qa',dict(scope,kind='RUNTIME_VALIDATION',actorRole='qa-agent'))}
  approved={'status':'APPROVED_ASSETS_PRESENT','assets':[asset],'admissionPolicy':{'version':1,'status':'APPROVED','approval':proof('policy',{'kind':'ADMISSION_POLICY_APPROVAL','policyVersion':1,'actorRole':'product-owner','decision':'APPROVED'})}}
  validate_runtime(root,approved,set())
  def reject(label,mutate,refs=None):
   bad=copy.deepcopy(approved);mutate(bad)
   try:validate_runtime(root,bad,refs or set())
   except (AssertionError,KeyError,ValueError,OSError):return
   raise AssertionError('negative admission case accepted: '+label)
  reject('unapproved policy',lambda x:x.update(admissionPolicy=empty['admissionPolicy']))
  reject('missing policy proof',lambda x:x['admissionPolicy'].update(approval=None))
  reject('missing master proof',lambda x:x['assets'][0].pop('masterApproval'))
  reject('unapproved license',lambda x:x['assets'][0].update(licenseStatus='PENDING'))
  reject('wrong proof scope',lambda x:x['assets'][0].update(masterAssetRef='OTHER'))
  reject('wrong evidence role or kind',lambda x:x['assets'][0].update(runtimeEvidence=x['assets'][0]['masterApproval']))
  reject('tampered evidence hash',lambda x:x['assets'][0]['runtimeEvidence'].update(sha256='0'*64))
  reject('reference image reuse',lambda x:None,{digest})
  reject('duplicate asset',lambda x:x['assets'].append(copy.deepcopy(asset)))
  reject('missing inventory entry',lambda x:x.update(assets=[],status='BLOCKED_NO_APPROVED_ASSETS'))
 print('PASS: admission synthetic positive/negative cases; no real approval issued')

runtime=load('13-RUNTIME-ASSETS/RUNTIME_ASSET_MANIFEST.json')
validate_runtime(r,runtime,{x['sha256'] for x in e['reviewFiles']+s['files']})
assert not (r/'14-HISTORICAL-ARCHIVE').exists() and not (r/'12-TEST-ASSETS').exists()
self_test()
print('PASS: actual reference files',len(e['reviewFiles']),'research resource files',len(s['files']),'runtime assets',len(runtime['assets']))
