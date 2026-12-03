from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parents[1]
def load(p):return json.loads((r/p).read_text(encoding='utf8'))
d=load('04-UI-UX/UI_COMPONENT_CONTRACT.json'); screens=load('04-UI-UX/PAGE_REGISTRY.json')['screens']; c=d['components']; m=d['screens']
assert d['status']=='TEST_ONLY_NOT_VISUAL_APPROVED' and d['designViewportDp']==[375,812]
assert set(m)=={s['screenId'] for s in screens}
for k,v in c.items():
 assert v['assetId'] is None and v['approval']=='TEST_ONLY' and v['implementationKind']=='PENDING_APPROVED_MASTER_EXTRACTION'
 assert set(['default','disabled','loading','error'])<=set(v['states'])
 assert len(v['designSizeDp'])==2 and all(x is None or x>0 for x in v['designSizeDp'])
for k,v in m.items():
 assert v['status']=='TEST_ONLY' and v['doesNotAuthorizeActions'] is True
 assert len(v['components'])==len(set(v['components'])) and set(v['components'])<=set(c)
assert set(d['sharedOverlayComponents'])<=set(c)
assert set(m['SPLASH']['components'])=={'HUD_BRAND_SEAL','HUD_CTA_PRIMARY','UI_STATUS'}
assert all('HUD_WORLD_CLOCK' not in m[s['screenId']]['components'] for s in screens if s['dataDomain']=='RUN')
assert all('HUD_PERSON_SNAPSHOT' in m[k]['components'] for k in ['RANDOM_PERSON_PREVIEW','TARGET_PERSON_PREVIEW','PERSON_PROFILE'])
lock=d['visualMasterLock'];assert lock['status']=='REPRESENTATIVE_PAGES_PENDING' and lock['nextProductionScreen']=='FAMILY_HOME'
assert [x['screenId'] for x in lock['representativePages']]==['FAMILY_HOME','DIALOGUE_2D']
assert all(x['status']=='PENDING_USER_APPROVAL' for x in lock['representativePages'])
assert lock['productionOrder']==['PAGE_CONTRACT','ONE_FULL_PAGE','USER_APPROVE_FULL_PAGE','EXTRACT_REQUIRED_LAYERS','REGISTER_AND_VALIDATE','ENGINE_IMPLEMENTATION','NEXT_PAGE']
assert lock['sourceBindings']==[]
cat=load('05-ART-ASSETS/ASSET_CATALOG.json')['assets']; paths={a['path']:a for a in cat}
assert {x['path'] for x in lock['referenceSources']}==set(paths)
for x in lock['referenceSources']:
 assert hashlib.sha256((r/x['path']).read_bytes()).hexdigest()==x['sha256']==paths[x['path']]['sha256']
assert lock['familyHomeVisualTarget']['status']=='USER_SELECTED_VISUAL_TARGET_NOT_PAGE_APPROVAL' and lock['familyHomeVisualTarget']['requireNewCompleteMaster'] is True
sa=d['safeArea'];assert set(sa['appliesToScreenIds'])==set(m)
assert sa['designInsetsDp']=={'top':60,'bottom':34,'left':16,'right':16} and sa['designContentRectDp']==[16,60,359,778]
assert sa['designOnlyInsets'] and sa['runtimeDynamic'] and not sa['drawSystemChrome']
assert sa['minimumTouchDp']==d['tokens']['minimumTouchDp']==44 and len(sa['testViewportsDp'])==7
assert set(sa['deviceTests']) >= {'灵动岛','刘海','安卓开孔','微信胶囊','底部手势','滑牌边缘手势'}
h=sa['compactHeader'];assert h['backTouchSizeDp']==[44,44] and h['backTouchTopDp']==60 and h['backVisualSizeRangeDp']==[32,36] and not h['extraDecorativeTopSpacerAllowed'] and h['reserveActualCapsuleRect']
tp=d['typographyAcceptance'];assert tp['status']=='TEST_ONLY_NOT_VISUAL_APPROVED' and tp['runtimeAllowed'] is False
assert set(tp['roleBindings'])<=set(c)
assert all(role in tp['roles'] for fields in tp['roleBindings'].values() for role in fields.values())
assert all(token in d['tokens'] for role in tp['roles'].values() for token in role.values())
print('PASS:',len(m),'screen mappings,',len(c),'component tokens, master approval precedes extraction; safe area and typography specifications intact; no visual/device approval')
