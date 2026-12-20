#!/usr/bin/env python3
"""Validate current delivery package. Run in unpacked package: python 08-QA/VALIDATE_PACKAGE.py"""
import json, pathlib, hashlib, re, sys, ast
ROOT = pathlib.Path(__file__).resolve().parents[1]
errors=[]
def require(cond,msg):
 if not cond: errors.append(msg)
def by_id(reg,sid):
 return next(s for s in reg['screens'] if s['screenId']==sid)
reg=json.loads((ROOT/'04-UI-UX/PAGE_REGISTRY.json').read_text(encoding='utf8'))
ids=[s['screenId'] for s in reg['screens']]
flows=[n['nodeId'] for n in reg['flowNodes']]
require(len(ids)==len(set(ids)),'duplicate screenId')
require(len(ids)==24,'expected 24 renderable screens')
require(flows==['ENTRY_CONFIRM'],'ENTRY_CONFIRM must be only nonrenderable processing gate')
for s in reg['screens']:
 sid=s['screenId']
 require(bool(s.get('entry')) and bool(s.get('behavior',{}).get('页面职责与绑定')),f'missing behavior {sid}')
 require(any(k.startswith('异常') for k in s.get('behavior',{})),f'missing failure state {sid}')
 for target in s.get('next',[]):require(target in ids+flows or target=='CALLER',f'bad main route {sid}->{target}')
 for target in s.get('navigationTargets',[]):require(target in ids,f'bad contextual route {sid}->{target}')
require(by_id(reg,'FAMILY_HOME').get('navigationTargets')==['GENEALOGY','BRANCHES','RESIDENCES','CHRONICLE'],'missing family home navigation')
require(by_id(reg,'PERSON_PROFILE').get('navigationMode')=='CALLER_RETURN','person profile return mode')
external=json.loads((ROOT/'05-ART-ASSETS/ASSET_REVIEW_EXTERNAL.json').read_text(encoding='utf8'))
external_by_path={a['path']:a for a in external['reviewFiles']+external['aliases']}
require(len(external_by_path)==len(external['reviewFiles'])+len(external['aliases']),'duplicate external paths')
require(external['productionApprovedAssets']==[],'external asset cannot be runtime approved')
for name,a in external_by_path.items():
 p=ROOT/name
 if p.is_file():require(hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256'],'external hash mismatch '+name)
 if 'storagePath' in a:
  stored=ROOT/a['storagePath'];require(stored.is_file() and stored.stat().st_size==a['sizeBytes'] and hashlib.sha256(stored.read_bytes()).hexdigest()==a['sha256'],'review storage mismatch '+name)
 if 'canonicalPath' in a:
  c=ROOT/a['canonicalPath'];require(c.is_file() and hashlib.sha256(c.read_bytes()).hexdigest()==a['sha256'],'alias canonical mismatch '+name)
asset=json.loads((ROOT/'05-ART-ASSETS/ASSET_CATALOG.json').read_text(encoding='utf8'))
for a in asset['assets']:
 p=ROOT/a['path'];require(p.is_file() or (a["path"] in external_by_path and external_by_path[a["path"]]["sha256"]==a["sha256"]),f'missing asset {a["path"]}')
 if p.is_file():require(hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256'],f'asset hash mismatch {a["path"]}')
 require(a['approvalStatus'] in ('REFERENCE_ONLY','ART_CANDIDATE') and a.get('readyForProduction') is False,'unapproved reference or candidate cannot be admitted to production')
manifest=json.loads((ROOT/'MANIFEST.json').read_text(encoding='utf8'))
entries={x['path']:x for x in manifest['files']}
def package_file(p):
 return p.is_file() and '.git' not in p.relative_to(ROOT).parts and p!=ROOT/'MANIFEST.json'
for p in ROOT.rglob('*'):
 rel=p.relative_to(ROOT)
 if '.git' in rel.parts:continue
 require(not p.is_symlink() and not any(x in ('__pycache__','.DS_Store','.pytest_cache') for x in rel.parts) and not p.name.endswith(('.pyc','.pyo')) and not p.name.startswith('.manifest-'),'unsafe or temporary package path '+rel.as_posix())
if errors:
 print('FAIL:',*errors,sep='\n - ');sys.exit(1)
actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if package_file(p)}
require(actual==set(entries),'manifest file paths mismatch')
require(len(entries)==len(manifest['files']),'duplicate manifest entry')
root_path=re.compile(r'(?<![A-Za-z0-9_/-])(?:0[0-9]|1[0-4])-[A-Z0-9-]+(?:/[A-Za-z0-9_.-]+)+')
for f in ROOT.rglob('*'):
 if not package_file(f):continue
 if f.suffix in ('.json','.geojson','.md','.py'):
  try:
   src=f.read_text(encoding='utf8')
   if f.suffix in ('.json','.geojson'):json.loads(src)
   if f.suffix=='.py':ast.parse(src)
   if f.suffix!='.py':
    for ref in root_path.findall(src):
     ref=ref.rstrip('.')
     require((ROOT/ref).exists() or (f.parent/ref).exists(),f'broken concrete path {f.relative_to(ROOT)} -> {ref}')
  except Exception as e:errors.append(f'invalid source {f.relative_to(ROOT)}: {e}')

for name,item in entries.items():
 p=ROOT/name
 if p.exists():
  data=p.read_bytes();require(item['sizeBytes']==len(data),f'bad manifest size {name}')
  require(item['sha256']==hashlib.sha256(data).hexdigest(),f'bad manifest hash {name}')
for p in ROOT.rglob('*.md'):
 if not package_file(p):continue
 if p.relative_to(ROOT).parts[0] in ('11-REVIEW-ASSETS','12-TEST-ASSETS','13-RUNTIME-ASSETS','14-HISTORICAL-ARCHIVE'):continue
 src=p.read_text(encoding='utf8')
 for target in re.findall(r'\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)',src):
  if '://' not in target and not target.startswith('#'):
   require((p.parent/target).exists() or (p.parent/target).resolve().relative_to(ROOT).as_posix() in external_by_path,f'broken markdown link {p.relative_to(ROOT)} -> {target}')
for sid in ['GENEALOGY','BRANCHES','CHRONICLE','RUN_JOURNAL','RUN_END','LOCATION_OVERVIEW_2D','PERSON_PROFILE']:
 card=by_id(reg,sid)['entry']
 require('游戏启动入口或由合法模块导航进入' not in card, f'generic entry must be resolved: {sid}')
require(not any('_INTERNAL-ARCHIVE' in x for x in actual),'archive should not ship with current delivery')
require(not any('/entry-prototype/' in '/'+x or '/cocos-ui-slice/' in '/'+x for x in actual),'implementation/demo folders must not ship with command package')
# P0 isolated overlay: structural checks only, not runtime acceptance.
p0=reg.get('p0InteractionTest',{})
qa=json.loads((ROOT/'03-GAMEPLAY/SIMULATION_PRODUCTION/EMERGENT_QA_CASES.json').read_text(encoding='utf8'))
ev=qa.get('p0InteractionEvidence',{})
require(p0.get('id')=='P0-INTERACTION-TEST-01' and p0.get('status')=='APPROVED_TEST_ONLY' and p0.get('scope')=='NEW_ISOLATED_RUNS_ONLY' and p0.get('productionEnabled') is False and p0.get('runtimeAcceptance')=='NOT_TESTED','P0 isolation scope')
require('ADVANCE' not in by_id(reg,'SITUATION_2D')['actions'] and 'FAMILY_HOME' not in by_id(reg,'SITUATION_2D')['navigationTargets'] and 'ABANDON_RUN' not in by_id(reg,'FAMILY_HOME')['actions'],'P0 formal controls unchanged')
require(reg['lifecycleRouteCandidate']['rules']['abandonCommandEnabled'] is False,'original lifecycle candidate unchanged')
require(p0.get('screenActionOverlay')=={'SITUATION_2D':['ADVANCE'],'FAMILY_HOME':['ABANDON_RUN']} and p0.get('navigationOverlay')=={'SITUATION_2D':['FAMILY_HOME']},'P0 isolated controls')
rules=p0.get('rules',{})
require(rules.get('abandonAllowedStates')==['active','paused'] and all(rules.get(x) is False for x in ['automaticAdvanceOnRestore','automaticContinuousAdvance','abandonRewards','abandonAdditionalPenalty','abandonRefund','abandonCreatesSettlement','abandonAllowsFreeReroll','navigationMutatesBusinessState','manualNaturalEndAllowed']) and all(rules.get(x) is True for x in ['explicitAdvance','advanceUsesSharedScheduler','observationReadOnly','abandonReleaseAtomicOrRecoverable','entryRequiresAuthoritativeRelease']),'P0 rules')
gate=p0.get('entryGateOverlay',{})
require(gate.get('nodeId')=='ENTRY_CONFIRM' and set(gate.get('requiredChecks',[]))=={'approvedApplicableLifecyclePolicy','approvedApplicableSettlementPolicy','approvedApplicableSeasonAttributionPolicy','requiredCoverage'} and gate.get('beforeNewRunOrEntitlementConsumption') is True and gate.get('restoreExistingCommittedRequestFirst') is True,'P0 preflight ordering')
caseids=[x['id'] for x in qa['scenarios']]
require(len(caseids)==len(set(caseids)) and len(p0.get('caseIds',[]))==6 and set(p0['caseIds'])<=set(caseids) and p0['caseIds']==ev.get('caseIds') and ev.get('policy')==p0.get('id') and ev.get('productionEnabled') is False and ev.get('actualRuntimeEvidenceRequired') is True and qa['firstPlayableEvidenceFocus']['executionRules']['existingCaseIdsOnly'] is True,'P0 isolated QA scope')
if errors:
 print('FAIL:',len(errors));print('\n'.join(' - '+e for e in errors));sys.exit(1)
print(f'PASS: {len(ids)} screens, {len(flows)} flow node, {len(asset["assets"])} reference/candidate catalog assets, {len(actual)} manifest files')
