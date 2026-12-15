from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parents[1]
def load(p):return json.loads((r/p).read_text(encoding='utf8'))
d=load('04-UI-UX/UI_COMPONENT_CONTRACT.json'); screens=load('04-UI-UX/PAGE_REGISTRY.json')['screens']; c=d['components']; m=d['screens']
assert d['status']=='TEST_ONLY_NOT_VISUAL_APPROVED' and d['designViewportDp']==[375,812]
assert set(m)=={s['screenId'] for s in screens}
for k,v in c.items():
 assert v['assetId'] is None and v['approval']=='TEST_ONLY' and v['implementationKind']=='PENDING_APPROVED_MASTER_EXTRACTION'
 assert 'default' in v['states'] and len(v['states'])==len(set(v['states']))
 assert set(v['states'])<= {'default','disabled','loading','error','pressed','selected'}
 if k in ('HUD_BRAND_SEAL','HUD_TITLE'):assert v['states']==['default']
 elif k=='HUD_BACK':assert set(v['states'])=={'default','disabled','pressed'}
 else:assert {'default','disabled','loading','error'}<=set(v['states'])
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
assert lock['productionOrder']==['PAGE_CONTRACT','ONE_FULL_PAGE','USER_APPROVE_FULL_PAGE','EXTRACT_REQUIRED_LAYERS','REGISTER_AND_VALIDATE','NEXT_PAGE']
assert any('下一页不等待正式工程实现' in rule and 'VISUAL-BASELINE-001' in rule and 'DATA-001' in rule for rule in lock['rules'])
assert lock['sourceBindings']==[]  # 当前未获批基线的断言，不是未来审批流程；有实际审批后须同步更新源校验与准入门禁。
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

# Proposed production controls: validate structure, never approve a visual.
pc=d['productionControls']
assert pc['status']=='PROPOSED_TEST_ONLY_REVIEW'
assert pc['retryPolicy']['maxAttemptsWithUnchangedInputs']==1
assert pc['retryPolicy']['maxRepeatedFailureBeforeStop']==2
rr=pc['referenceRecovery']; target=lock['familyHomeVisualTarget']
assert rr['status']=='REGISTERED_REFERENCE_ONLY'
assert rr['referencePath']==target['path']
ref=next(x for x in lock['referenceSources'] if x['path']==rr['referencePath'])
assert rr['sha256']==ref['sha256'] and rr['scope']==ref['scope']=='FAMILY_HOME_VISUAL_TARGET_ONLY'
assert paths[ref['path']]['approvalStatus']=='REFERENCE_ONLY' and paths[ref['path']]['readyForProduction'] is False
assert rr['masterApproval']=='PENDING_USER_APPROVAL' and target['requireNewCompleteMaster'] is True
assert pc['controlledFinalization']['status']=='PROPOSED_NOT_APPROVED'
sp=pc['stageInputPolicy']; assert sp['status']=='PROPOSED_NOT_APPROVED'
assert set(sp)=={'status','FIRST_MASTER_REVIEW','EXACT_REUSE_REVIEW','EXTRACTION','RUNTIME_ADMISSION','rule'}
assert not {'componentSourceBindings','sourceApprovalRefs'} & set(pc['requiredInputFields'])
assert 'actual existing componentSourceBindings' in sp['EXACT_REUSE_REVIEW']['required']
assert 'approved full-page or full-scene master' in sp['EXTRACTION']['required']
iso=pc['isolatedAssemblyReview']
assert iso['status']=='TEST_ONLY_NOT_APPROVED' and iso['scope']=='V4_ISOLATED_CANDIDATES_ONLY'
assert iso['formalProductionInputUnchanged'] is True and iso['fullMasterExtractionApprovalUnchanged'] is True and iso['runtimeAdmissionAllowed'] is False
assert len(iso['requires'])==4 and iso['authority']=='05-ART-ASSETS/SCENE_RUNTIME_BINDING.json#/controlledSceneRequirements/testOnlyHandoff'
assert load('05-ART-ASSETS/SCENE_RUNTIME_BINDING.json')['controlledSceneRequirements']['testOnlyHandoff']['status']=='TEST_ONLY_NOT_APPROVED'
# V4 candidate only: validate stage references and preserved formal gates.
v4=load('05-ART-ASSETS/SCENE_RUNTIME_BINDING.json')['controlledSceneRequirements']['v4ProductionPathCandidate']
assert v4['status']=='TEST_ONLY_PROPOSED_NOT_APPROVED' and v4['scope']=='V4_EXISTING_SLICE_ONLY'
assert [x['stage'] for x in v4['stages']]==['SPACE_VERIFICATION','INDEPENDENT_ASSET_CANDIDATES','CONTROLLED_ENGINE_COMPOSITION','WHOLE_PAGE_VISUAL_REVIEW','PRODUCTION_CHANGE_REVIEW']
assert all(x['inputs'] and x['outputs'] and x['failure'] for x in v4['stages'])
assert {'V1_ACTUAL_CREATOR_PREVIEW','A_B_REOPEN','FOOT_CONTACT_OCCLUSION','SAME_SOURCE_DIALOGUE_CROP'}<=set(v4['stages'][0]['inputs'])
assert {'CLEAN_BACKGROUND','REQUIRED_OCCLUSION_OR_STATE_LAYERS','IDENTITY_BOUND_ACTORS','SHARED_UI_COMPONENTS'}<=set(v4['stages'][1]['outputs'])
assert {'ACTUAL_CREATOR_CAPTURE','A_B_REUSE_COMPARISON','EDITABLE_COMPOSITION'}<=set(v4['stages'][2]['outputs'])
assert v4['wholePageIsVisualAcceptanceTarget'] and not v4['wholePageBitmapIsMandatoryAssetSource']
assert v4['actualEngineEvidenceRequired'] and v4['formalProductionOrderUnchanged'] and v4['referenceInspectionRequired']
assert not any(v4[k] for k in ('runtimeAdmissionAllowed','freeBuildingAssemblyAllowed','newBusinessActionsAllowed'))
assert iso['candidateStageSource']=='SCENE_RUNTIME_BINDING.json#/controlledSceneRequirements/v4ProductionPathCandidate'
classes=load('05-ART-ASSETS/SCENE_RUNTIME_BINDING.json')['screenClasses']
class_by_id={sid:k for k,ids in classes.items() for sid in ids}
assert sum(map(len,classes.values()))==len(m)==len(class_by_id)
assert set(class_by_id)==set(m)
assert c['HUD_BRAND_SEAL']['presentationVariants']['compactHeader']['visualMaxSizeDp']==[32,32]
for s in screens:
 sid=s['screenId'];p=m[sid]['productionInput']
 assert p['pageContractRef']==f'04-UI-UX/SCREENS/{sid}.md' and (r/p['pageContractRef']).is_file()
 assert p['screenClass']==class_by_id[sid]
 assert p['status']=='BLOCKED_INPUT' and p['layoutRef']==f'#/layoutCandidates/layouts/{sid}' and p['layoutApproval']=='PENDING_USER_REVIEW' and p['componentSourceBindings']==[]
 assert set(p['requiredStateIds'])=={'loading','success','empty','invalid','failure'}
 assert bool(p.get('sceneBindingRequired'))==(class_by_id[sid]=='WORLD_SCENE_SCREEN')
 if s['dataDomain']=='RUN':assert p['clockBinding']=='UI_STATUS_RUN_CLOCK' and 'UI_STATUS' in m[sid]['components']
assert 'HUD_BRAND_SEAL' in m['FAMILY_HOME']['components']
assert m['DIALOGUE_2D']['productionInput']['layoutRequirements']['status']=='TEST_ONLY_NEEDS_LAYOUT_APPROVAL'
print('PASS: production input controls for 24 screens; all unbound layouts blocked; no approval changed')

# Candidate geometry and component coverage only; no source/visual/device approval.
lc=d['layoutCandidates']; assert lc['status']=='PROPOSED_NOT_APPROVED'
assert lc['viewportDp']==[375,812] and lc['safeRectDp']==[16,60,343,718]
assert set(lc['layouts'])==set(m)
assert set(lc['sharedStatePolicy'])=={'loading','success','empty','invalid','failure'}
def rect_ok(rect,edge=False):
 x,y,w,h=rect
 assert w>0 and h>0 and x>=(0 if edge else 16) and y>=(0 if edge else 60)
 assert x+w<=(375 if edge else 359) and y+h<=(812 if edge else 778)
for s in screens:
 sid=s['screenId'];l=lc['layouts'][sid]
 assert l['status']=='TEST_ONLY_LAYOUT_CANDIDATE' and l['legalActionRefs']==s['actions']
 rs={z['id']:z for z in l['regions']}
 assert len(rs)==len(l['regions'])
 assert {a for z in rs.values() for a in z['components']}==set(m[sid]['components'])
 for z in rs.values():
  rect_ok(z['rectDp'],z['mode'] in ('scene','map','background'))
  if z['id']=='actions':assert z['rectDp'][3]>=44
 for variant in [{},*l['variants'].values()]:
  assert set(variant.get('hiddenRegions',[]))<=set(rs)
  for rid,rect in variant.get('regionOverrides',{}).items():
   rect_ok(rect,rs[rid]['mode'] in ('scene','map','background'))
  active=[variant.get('regionOverrides',{}).get(k,z['rectDp']) for k,z in rs.items() if z['mode']!='background' and k not in variant.get('hiddenRegions',[])]
  for i,(x,y,w,h) in enumerate(active):
   for a,b,cw,ch in active[i+1:]:
    assert not (x<a+cw and a<x+w and y<b+ch and b<y+h), (sid,'overlapping active regions')
  for rid,z in rs.items():
   if rid in variant.get('hiddenRegions',[]):continue
   rect=variant.get('regionOverrides',{}).get(rid,z['rectDp'])
   for cid in z['components']:
    cw,ch=c[cid]['designSizeDp']
    if cid=='HUD_BRAND_SEAL' and rid=='header':cw,ch=c[cid]['presentationVariants']['compactHeader']['visualMaxSizeDp']
    assert cw is None or cw<=rect[2], (sid,rid,cid,'component width')
    assert ch is None or ch<=rect[3], (sid,rid,cid,'component height')
   if rid=='actions':assert rect[3]>=sa['minimumTouchDp']
home=lc['layouts']['FAMILY_HOME']
# Identity group capacity, not just isolated component bounds.
identity=next(z for z in home['regions'] if z['id']=='identity')
iw,ih=identity['rectDp'][2:]
inner=identity['internalLayoutCandidate']
assert inner['status']=='TEST_ONLY_LAYOUT_CANDIDATE'
def check_identity_rows(rows, width, height, compact):
 assert [z['id'] for z in rows]==['name','clock','summary']
 for z in rows:
  x,y,w,h=z['rectDp']; assert x>=0 and y>=0 and w>0 and h>0 and x+w<=width and y+h<=height
 for i,z in enumerate(rows):
  x,y,w,h=z['rectDp']
  for other in rows[i+1:]:
   a,b,cw,ch=other['rectDp']; assert not (x<a+cw and a<x+w and y<b+ch and b<y+h)
 assert rows[0]['rectDp'][3]>=d['tokens']['titleFontDp']
 assert rows[1]['rectDp'][3]>=c['HUD_WORLD_CLOCK']['designSizeDp'][1]
 if compact:
  assert rows[0]['rectDp'][1]==rows[1]['rectDp'][1]
 else:
  assert rows[0]['rectDp'][1]+rows[0]['rectDp'][3]<=rows[1]['rectDp'][1]
 assert max(z['rectDp'][1]+z['rectDp'][3] for z in rows[:2])<=rows[2]['rectDp'][1]
 summary=rows[2]; assert summary['rectDp'][3]>=d['tokens']['captionFontDp']+d['tokens']['bodyLineHeightDp']
 assert summary['fields']==['member overview','family resource overview','family reputation overview']
 cols=summary['columnsDp']; assert len(cols)==3
 assert all(x>=0 and w>0 and x+w<=summary['rectDp'][2] for x,w in cols)
 assert all(x+w<=a for (x,w),(a,b) in zip(cols,cols[1:]))
 assert summary['labelRole']=='caption' and summary['valueRole']=='body'
assert inner['overflowPolicy']
check_identity_rows(inner['rows'],iw,ih,True)
variants=home['variants']
assert set(variants)=={'recentEmpty','stackedIdentity','stackedIdentityRecentEmpty'}
regions={z['id']:z['rectDp'] for z in home['regions']}
for name,v in variants.items():
 assert not v['hiddenRegions']
 assert set(v['regionOverrides'])==({'scene','recent'} if name=='recentEmpty' else {'identity','scene'} if name=='stackedIdentity' else {'identity','scene','recent'})
 if name.startswith('stackedIdentity'):
  assert v['identityRowsRef']=='stackedFallbackRows'
  check_identity_rows(inner[v['identityRowsRef']],*v['regionOverrides']['identity'][2:],False)
 if name in ('recentEmpty','stackedIdentityRecentEmpty'):
  assert 'not loading, unknown or failed' in v['stateCondition']
for normal,empty in ((regions,{**regions,**variants['recentEmpty']['regionOverrides']}),({**regions,**variants['stackedIdentity']['regionOverrides']},{**regions,**variants['stackedIdentityRecentEmpty']['regionOverrides']})):
 assert empty['scene'][3]-normal['scene'][3]==normal['recent'][3]-empty['recent'][3]>0
 assert normal['navigation']==empty['navigation']==regions['navigation']
 assert normal['actions']==empty['actions']==regions['actions']
 assert normal['navigation'][3]>=sa['minimumTouchDp']
 assert normal['actions'][3]>=sa['minimumTouchDp']
print('PASS: FAMILY_HOME compact/stacked identity x verified empty/non-empty geometry; text fit and devices not tested')
assert lc['layouts']['FAMILY_HOME']['navigationTargets']==['GENEALOGY','BRANCHES','RESIDENCES','CHRONICLE']
assert 'UI_PERSON_ROW' in m['RANDOM_PERSON_PREVIEW']['components']
assert 'decision' in lc['layouts']['DIALOGUE_2D']['variants']['ordinary']['hiddenRegions']
random_snapshot=next(z for z in lc['layouts']['RANDOM_PERSON_PREVIEW']['regions'] if z['id']=='snapshot')
target_snapshot=next(z for z in lc['layouts']['TARGET_PERSON_PREVIEW']['regions'] if z['id']=='snapshot')
assert random_snapshot['components']==target_snapshot['components']==['HUD_PERSON_SNAPSHOT']
assert random_snapshot['fields']==target_snapshot['fields']
assert target_snapshot['rectDp'][1]==118 and target_snapshot['rectDp'][3]>=random_snapshot['rectDp'][3]
assert set(lc['layouts']['DIALOGUE_2D']['stateVariantPolicy'])==set(m['DIALOGUE_2D']['productionInput']['visualStates'])
print('PASS: 24 candidate page layouts, geometry and component coverage; no approved visual or device validation')
