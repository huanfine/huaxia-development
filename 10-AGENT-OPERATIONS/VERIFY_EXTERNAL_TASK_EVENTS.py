#!/usr/bin/env python3
"""Validate an external Agent task event export. Never changes the command package."""
import argparse, hashlib, json, re, sys, tempfile
from pathlib import Path
from datetime import datetime

OPERATIONS = Path(__file__).resolve().parent
TASKS = {t['taskId']:t for t in json.loads((OPERATIONS/'TASK_QUEUE.json').read_text())['tasks']}
EVENT_TYPES = set(json.loads((OPERATIONS/'TASK_EVENT_SCHEMA.json').read_text())['eventTypes'])
SHA = re.compile(r'^[a-fA-F0-9]{64}$')
PRODUCT_APPROVAL_TASKS = {'ART-001','VISUAL-BASELINE-001'}
def dispatch_role(tid):
 return 'product-owner' if TASKS[tid]['ownerRole']=='coordinator' else 'coordinator'
def acceptance_role(tid):
 return 'qa-agent' if TASKS[tid]['ownerRole']=='coordinator' else 'coordinator'

TRANSITIONS = {
 'DISPATCHED': (None, 'ASSIGNED'),
 'STARTED': ('ASSIGNED|CHANGES_REQUESTED', 'IN_PROGRESS'),
 'SUBMITTED': ('IN_PROGRESS', 'SUBMITTED'),
 'REVIEW_STARTED': ('SUBMITTED','IN_REVIEW'),
 'QA_RECORDED': ('IN_REVIEW','IN_REVIEW'),
 'APPROVAL_RECORDED': ('IN_REVIEW','IN_REVIEW'),
 'ACCEPTED': ('IN_REVIEW','ACCEPTED'),
 'CHANGES_REQUESTED': ('IN_REVIEW','CHANGES_REQUESTED'),
 'BLOCKED_DECISION': ('*','BLOCKED_DECISION'),
 'BLOCKED_EVIDENCE': ('*','BLOCKED_EVIDENCE'),
 'UNBLOCKED': ('BLOCKED_DECISION|BLOCKED_EVIDENCE','ASSIGNED'),
 'DEFECT_REOPENED': ('ACCEPTED','AT_RISK'),
}

def validate_evidence_register(register, root, tasks):
 """Verify exported local file copies, not the real-world authenticity of evidence."""
 errors=[]; by_id={}
 if not isinstance(register,dict) or not isinstance(register.get('evidence'),list):
  return {},['evidence register must have evidence array']
 root=Path(root).resolve()
 for i,e in enumerate(register['evidence']):
  tag=f'evidence[{i}]'
  if not isinstance(e,dict):errors.append(tag+' not object');continue
  eid=e.get('evidenceId');tid=e.get('taskId');kind=e.get('kind');sha=e.get('sha256')
  relative=e.get('path'); reviewer=e.get('reviewerRole')
  if not isinstance(eid,str) or not eid or eid in by_id:errors.append(tag+' missing or duplicate evidenceId');continue
  if tid not in tasks:errors.append(tag+' unknown taskId');continue
  if not isinstance(kind,str) or not kind:errors.append(tag+' invalid kind')
  if not isinstance(reviewer,str) or reviewer==tasks[tid]['ownerRole'] or not reviewer:
   errors.append(tag+' evidence not independently reviewed')
  if not isinstance(sha,str) or not SHA.fullmatch(sha):errors.append(tag+' invalid sha256');continue
  if not isinstance(relative,str) or not relative:errors.append(tag+' invalid path');continue
  target=(root/relative).resolve()
  if not target.is_relative_to(root):errors.append(tag+' file escapes evidence root');continue
  if not target.is_file():errors.append(tag+' missing evidence file');continue
  data=target.read_bytes()
  if not data:errors.append(tag+' empty evidence file')
  if hashlib.sha256(data).hexdigest()!=sha.lower():errors.append(tag+' hash mismatch')
  by_id[eid]=e
 return by_id,errors

def validate(payload, expected_sha, evidence_index=None, evidence_root=None):
 errors=[]
 def bad(x): errors.append(x)
 if not SHA.fullmatch(expected_sha): bad('expected command package SHA256 invalid')
 if not isinstance(payload,dict): return ['records must be an object']
 events=payload.get('events')
 if not isinstance(events,list): return ['events must be an array']
 states={}; seen=set(); accepted=set(); dispatched=set(); last_time={}; reviewers={}; approvals={}; submitted_evidence={}; review_evidence={}
 evidence_by_id={}; evidence_seen={}
 if evidence_index is not None:
  if evidence_root is None:bad('evidence root missing')
  else:
   evidence_by_id,register_errors=validate_evidence_register(evidence_index,evidence_root,TASKS)
   errors.extend(register_errors)


 for pos,e in enumerate(events):
  p=f'event[{pos}]'
  if not isinstance(e,dict):bad(p+' not object');continue
  eid=e.get('eventId');tid=e.get('taskId');kind=e.get('eventType');role=e.get('actorRole')
  if not isinstance(eid,str) or not eid:bad(p+' missing eventId')
  elif eid in seen:bad(p+' duplicate eventId '+eid)
  seen.add(eid)
  if tid not in TASKS: bad(p+' unknown taskId');continue
  if kind not in EVENT_TYPES or kind not in TRANSITIONS:bad(p+' unknown eventType');continue
  if not isinstance(role,str) or not role:bad(p+' missing actorRole')
  if e.get('commandPackageSha256')!=expected_sha:bad(p+' wrong command package baseline')
  try:
   at=datetime.fromisoformat(e['at'].replace('Z','+00:00'))
   if at.tzinfo is None:raise ValueError()
   timestamp=at.timestamp()
   if timestamp < last_time.get(tid,float('-inf')):bad(p+' nonmonotonic task time')
   last_time[tid]=timestamp
  except (KeyError,TypeError,ValueError):bad(p+' invalid timezone timestamp')
  refs=e.get('evidenceRefs');
  if not isinstance(refs,list) or any(not isinstance(x,str) or not x for x in refs):bad(p+' invalid evidenceRefs');refs=[]
  if evidence_index is not None:
   for ref in refs:
    if ref not in evidence_by_id:bad(p+' unregistered evidence reference '+ref)
    elif evidence_by_id[ref]['taskId']!=tid:bad(p+' cross-task evidence '+ref)
    else:evidence_seen.setdefault(tid,set()).add(ref)
  current=states.get(tid)
  previous,after=TRANSITIONS[kind]
  if kind=='DEFECT_REOPENED':
   if role not in ('coordinator','qa-agent') or role==TASKS[tid]['ownerRole'] or not refs:bad(p+' defect reopening needs independent review evidence')
   if current!='ACCEPTED':bad(p+' defect reopen requires prior ACCEPTED')
   states[tid]='AT_RISK';accepted.discard(tid)
   # Invalidate accepted downstream tasks and prevent new dispatch based on stale parents.
   changed=True
   while changed:
    changed=False
    for candidate in list(accepted):
     if any(dep not in accepted for dep in TASKS[candidate].get('dependsOn',[])):
      accepted.remove(candidate);states[candidate]='AT_RISK';changed=True
   continue
  if kind.startswith('BLOCKED_'):
   if current=='ACCEPTED':bad(p+' cannot block already accepted task')
   states[tid]=after;continue
  allowed=previous=='*' or (current in previous.split('|') if isinstance(previous,str) else current==previous)
  if not allowed:bad(p+f' illegal transition {current}->{kind}')
  if kind=='DISPATCHED':
   if role!=dispatch_role(tid):bad(p+' dispatch role mismatch')
   for dep in TASKS[tid].get('dependsOn',[]):
    if dep not in accepted:bad(p+' dependency '+dep+' lacks accepted evidence')
   if not e.get('dispatchRecordId') or not refs:bad(p+' requires dispatch record evidence')
   if allowed and role==dispatch_role(tid) and e.get('dispatchRecordId') and refs and all(dep in accepted for dep in TASKS[tid].get('dependsOn',[])):
    dispatched.add(tid)
  if kind=='STARTED' and role!=TASKS[tid]['ownerRole']:
   bad(p+' start role mismatch')
  if kind=='SUBMITTED':
   # A new submission starts a fresh review; preserve old events, not old verdicts.
   submitted_evidence[tid]=set(refs)
   review_evidence.pop(tid,None);reviewers.pop(tid,None);approvals.pop(tid,None)
   if role!=TASKS[tid]['ownerRole']:bad(p+' submission role mismatch')
   if not e.get('artifactIndexRef') or not refs:bad(p+' missing artifact index and evidence')
  if kind=='REVIEW_STARTED':
   if role not in ('coordinator','qa-agent') or role==TASKS[tid]['ownerRole']:bad(p+' review must be independent coordinator or QA')
  if kind=='QA_RECORDED':
   review_evidence.setdefault(tid,set()).update(refs)
   if role not in ('qa-agent','coordinator') or role==TASKS[tid]['ownerRole']:bad(p+' QA review not independent of executing role')
   criteria=e.get('criteriaResults')
   required=TASKS[tid]['acceptance']
   if not isinstance(criteria,dict) or set(criteria)!=set(required):bad(p+' QA criteria coverage not exact')
   elif any(v not in ('PASS','FAIL','NOT_TESTED') for v in criteria.values()):bad(p+' invalid QA verdict')
   # Each PASS must identify concrete evidence submitted or reviewed for this criterion.
   mapping=e.get('criteriaEvidenceRefs')
   if not isinstance(mapping,dict) or set(mapping)!=set(required):
    bad(p+' criteriaEvidenceRefs coverage not exact')
   else:
    allowed_refs=submitted_evidence.get(tid,set()) | set(refs)
    for criterion in required:
     evidence_ids=mapping.get(criterion)
     if not isinstance(evidence_ids,list) or not evidence_ids or any(not isinstance(ref,str) or ref not in allowed_refs for ref in evidence_ids):
      bad(p+' criterion lacks submitted/reviewed evidence: '+criterion)
   reviewers[tid]=criteria
   if not refs:bad(p+' missing QA evidence refs')
  if kind=='APPROVAL_RECORDED':
   review_evidence.setdefault(tid,set()).update(refs)
   permitted=role!=TASKS[tid]['ownerRole'] and role in ('product-owner','coordinator','qa-agent','art-agent','research-agent','planning-agent')
   if tid in PRODUCT_APPROVAL_TASKS:
    permitted=role=='product-owner' and any(evidence_by_id.get(ref,{}).get('taskId')==tid and evidence_by_id.get(ref,{}).get('kind')=='product_owner_approval' for ref in refs)
   if not permitted:bad(p+' approval authority or product-owner evidence missing')
   if not refs or not e.get('approvalId'):bad(p+' approval lacks evidence/id')
   approvals[tid]=bool(permitted and refs and e.get('approvalId'))
  if kind=='ACCEPTED':
   if role!=acceptance_role(tid):bad(p+' acceptance role mismatch')
   if evidence_index is None:bad(p+' missing externally verified evidence register')
   else:
    eligible_refs=submitted_evidence.get(tid,set()) | review_evidence.get(tid,set())
    found={evidence_by_id[eid]['kind'] for eid in eligible_refs if eid in evidence_by_id}
    missing=set(TASKS[tid].get('requiredEvidenceKinds',[]))-found
    if missing:bad(p+' required evidence kinds missing: '+','.join(sorted(missing)))
    if any(dep not in accepted for dep in TASKS[tid].get('dependsOn',[])):bad(p+' accepted despite unaccepted dependency')
   if not e.get('acceptanceRecordId') or not refs:bad(p+' missing acceptance record evidence')
   verdict=reviewers.get(tid)
   if verdict is None or any(v!='PASS' for v in verdict.values()):bad(p+' lacks all-PASS QA review')
   if TASKS[tid].get('approvalRequired') and not approvals.get(tid):bad(p+' missing approval evidence')
   if allowed and evidence_index is not None and not missing and all(dep in accepted for dep in TASKS[tid].get('dependsOn',[])) and verdict and all(v=='PASS' for v in verdict.values()) and (not TASKS[tid].get('approvalRequired') or approvals.get(tid)) and role==acceptance_role(tid) and refs and e.get('acceptanceRecordId'):
    accepted.add(tid)
  if kind=='CHANGES_REQUESTED':
   submitted_evidence.pop(tid,None);review_evidence.pop(tid,None)
   if role not in ('coordinator','qa-agent'):bad(p+' changes requested role mismatch')
   reviewers.pop(tid,None);approvals.pop(tid,None);accepted.discard(tid)
  if kind=='UNBLOCKED':
   if role!=dispatch_role(tid) or not refs:bad(p+' unblocked requires authorized dispatch role evidence')
   if tid not in dispatched:bad(p+' unblocked cannot substitute for prior valid dispatch')
  states[tid]=after
 for tid in list(accepted):
  if any(dep not in accepted for dep in TASKS[tid].get('dependsOn',[])):
   bad('accepted task lost upstream acceptance '+tid)
 return errors

def examples(sha):
 from datetime import datetime
 def event(i,task,kind,role,**kw):
  return dict(eventId=f'e{i}',taskId=task,eventType=kind,actorRole=role,at=f'2026-11-15T12:{i:02d}:00+00:00',commandPackageSha256=sha,evidenceRefs=['evidence-'+str(i)],**kw)
 acceptance=TASKS['UX-001']['acceptance'];qa={x:'PASS' for x in acceptance};qa_refs={x:['evidence-2','evidence-4'] for x in acceptance}
 base=[event(0,'UX-001','DISPATCHED','coordinator',dispatchRecordId='dispatch-1'),event(1,'UX-001','STARTED','ux-agent'),event(2,'UX-001','SUBMITTED','ux-agent',artifactIndexRef='artifact-1'),event(3,'UX-001','REVIEW_STARTED','qa-agent'),event(4,'UX-001','QA_RECORDED','qa-agent',criteriaResults=qa,criteriaEvidenceRefs=qa_refs),event(5,'UX-001','APPROVAL_RECORDED','coordinator',approvalId='approval-1'),event(6,'UX-001','ACCEPTED','coordinator',acceptanceRecordId='acceptance-1')]
 with tempfile.TemporaryDirectory() as td:
  root=Path(td);index={'evidence':[]}
  for i in range(7):
   filename=f'evidence-{i}.txt';content=f'fake evidence {i}'.encode();(root/filename).write_bytes(content)
   index['evidence'].append({'evidenceId':f'evidence-{i}','taskId':'UX-001','kind':'ux_contract' if i==2 else 'state_coverage' if i==4 else 'independent_ux_review','path':filename,'sha256':hashlib.sha256(content).hexdigest(),'reviewerRole':'qa-agent'})
  good=validate({'events':base},sha,index,root)
  tests=[('valid-accepted',good,True),('missing-register',validate({'events':base},sha),False),('missing-qa',validate({'events':[e for e in base if e['eventType']!='QA_RECORDED']},sha,index,root),False),('missing-approval',validate({'events':[e for e in base if e['eventType']!='APPROVAL_RECORDED']},sha,index,root),False),('invalid-test',validate({'events':[dict(e,criteriaResults={k:('NOT_TESTED' if j==0 else 'PASS') for j,k in enumerate(acceptance)}) if e['eventType']=='QA_RECORDED' else e for e in base]},sha,index,root),False),('false-downstream-unlock',validate({'events':[event(0,'CLIENT-001','DISPATCHED','coordinator',dispatchRecordId='d-client')]},sha,index,root),False),('duplicate-events',validate({'events':base+[base[-1]]},sha,index,root),False),('wrong-role',validate({'events':[dict(base[0],actorRole='ux-agent')]+base[1:]},sha,index,root),False),('wrong-baseline',validate({'events':[dict(base[0],commandPackageSha256='0'*64)]+base[1:]},sha,index,root),False)]
  tests.append(('start-wrong-owner',validate({'events':[dict(e,actorRole='qa-agent') if e['eventType']=='STARTED' else e for e in base]},sha,index,root),False))
  tests.append(('dispatch-empty-evidence',validate({'events':[dict(e,evidenceRefs=[]) if e['eventType']=='DISPATCHED' else e for e in base]},sha,index,root),False))
  tampered={'evidence':[dict(e) for e in index['evidence']]};tampered['evidence'][0]['sha256']='0'*64
  tests.append(('tampered-evidence',validate({'events':base},sha,tampered,root),False))
  missingkind={'evidence':[dict(e) for e in index['evidence']]}
  for e in missingkind['evidence']:e['kind']='ux_contract'
  tests.append(('missing-required-kind',validate({'events':base},sha,missingkind,root),False))
  no_mapping=[dict(e) for e in base]
  no_mapping[4].pop('criteriaEvidenceRefs',None)
  tests.append(('missing-criterion-map',validate({'events':no_mapping},sha,index,root),False))
  bad_mapping=[dict(e) for e in base]
  bad_mapping[4]['criteriaEvidenceRefs']={k:['evidence-0'] for k in acceptance}
  tests.append(('unsubmitted-criterion-evidence',validate({'events':bad_mapping},sha,index,root),False))
  only_dispatch={'evidence':[dict(e) for e in index['evidence']]}
  for x in only_dispatch['evidence']:
   if x['evidenceId']=='evidence-2':x['kind']='independent_ux_review'
   if x['evidenceId']=='evidence-0':x['kind']='ux_contract'
  tests.append(('dispatch-evidence-not-delivery',validate({'events':base},sha,only_dispatch,root),False))
  # Synthetic evidence must be explicitly referenced again for a new review.
  def again(i,kind,role,ref,**kw):
   return dict(event(i,'UX-001',kind,role,**kw),evidenceRefs=[ref])
  resubmitted=[again(9,'STARTED','ux-agent','evidence-1'),again(10,'SUBMITTED','ux-agent','evidence-2',artifactIndexRef='artifact-2'),again(11,'REVIEW_STARTED','qa-agent','evidence-3')]
  fresh_qa=again(12,'QA_RECORDED','qa-agent','evidence-4',criteriaResults=qa,criteriaEvidenceRefs=qa_refs)
  fresh_approval=again(13,'APPROVAL_RECORDED','coordinator','evidence-5',approvalId='approval-2')
  signed=again(14,'ACCEPTED','coordinator','evidence-6',acceptanceRecordId='acceptance-2')
  rework=base[:6]+[again(7,'CHANGES_REQUESTED','qa-agent','evidence-4')]+resubmitted
  tests.append(('rework-fresh-review',validate({'events':rework+[fresh_qa,fresh_approval,signed]},sha,index,root),True))
  tests.append(('rework-start-wrong-owner',validate({'events':[dict(e,actorRole='qa-agent') if e['eventId']=='e9' else e for e in rework]+[fresh_qa,fresh_approval,signed]},sha,index,root),False))
  resumed=base[:6]+[again(7,'BLOCKED_EVIDENCE','coordinator','evidence-4'),again(8,'UNBLOCKED','coordinator','evidence-5')]+resubmitted
  tests.append(('resubmission-rejects-stale-review-and-approval',validate({'events':resumed+[signed]},sha,index,root),False))
  tests.append(('resubmission-rejects-stale-approval',validate({'events':resumed+[fresh_qa,signed]},sha,index,root),False))
  tests.append(('resubmission-fresh-review-and-approval',validate({'events':resumed+[fresh_qa,fresh_approval,signed]},sha,index,root),True))
  changed_submission=resumed[:-2]+[again(10,'SUBMITTED','ux-agent','evidence-5',artifactIndexRef='artifact-3'),resumed[-1]]
  tests.append(('resubmission-rejects-unreferenced-old-artifact',validate({'events':changed_submission+[fresh_qa,fresh_approval,signed]},sha,index,root),False))
  never_dispatched=[again(7,'BLOCKED_EVIDENCE','coordinator','evidence-4'),again(8,'UNBLOCKED','coordinator','evidence-5')]+resubmitted+[fresh_qa,fresh_approval,signed]
  tests.append(('unblock-without-dispatch-rejected',validate({'events':never_dispatched},sha,index,root),False))
  # Real task dependency graph, entirely synthetic external evidence.
  def chain_ref(tid,kind,n):
   eid=f'chain-{tid}-{n}';filename=eid+'.txt';content=eid.encode()
   (root/filename).write_bytes(content)
   independent='coordinator' if TASKS[tid]['ownerRole']=='qa-agent' else 'qa-agent'
   index['evidence'].append(dict(evidenceId=eid,taskId=tid,kind=kind,path=filename,sha256=hashlib.sha256(content).hexdigest(),reviewerRole=independent))
   return eid
  chain=[]
  for tid in ('UX-001','ART-001','QA-PLAN-001','DATA-001','VISUAL-BASELINE-001','CLIENT-001'):
   task=TASKS[tid];owner=task['ownerRole'];reviewer='coordinator' if owner=='qa-agent' else 'qa-agent'
   refs=[chain_ref(tid,k,n) for n,k in enumerate(task['requiredEvidenceKinds'])]
   def append_chain(kind,role,**kw):
    chain.append(dict(event(15+len(chain),tid,kind,role,**kw),evidenceRefs=refs))
   if tid in PRODUCT_APPROVAL_TASKS:refs.append(chain_ref(tid,'product_owner_approval',len(refs)))
   append_chain('DISPATCHED',dispatch_role(tid),dispatchRecordId='dispatch-'+tid)
   append_chain('STARTED',owner)
   append_chain('SUBMITTED',owner,artifactIndexRef='artifact-'+tid)
   append_chain('REVIEW_STARTED',reviewer)
   append_chain('QA_RECORDED',reviewer,criteriaResults={k:'PASS' for k in task['acceptance']},criteriaEvidenceRefs={k:refs for k in task['acceptance']})
   append_chain('APPROVAL_RECORDED','product-owner' if tid in PRODUCT_APPROVAL_TASKS else reviewer,approvalId='approval-'+tid)
   append_chain('ACCEPTED',acceptance_role(tid),acceptanceRecordId='acceptance-'+tid)
  # Exercise OPS itself, independent of the visual-baseline dependency chain.
  ops_tid='OPS-001';task=TASKS[ops_tid]
  ops_refs=[chain_ref(ops_tid,k,n) for n,k in enumerate(task['requiredEvidenceKinds'])]
  def ops_event(i,kind,role,**kw):
   return dict(event(i,ops_tid,kind,role,**kw),evidenceRefs=ops_refs)
  ops_chain=[
   ops_event(0,'DISPATCHED','product-owner',dispatchRecordId='dispatch-ops'),
   ops_event(1,'STARTED','coordinator'),
   ops_event(2,'SUBMITTED','coordinator',artifactIndexRef='artifact-ops'),
   ops_event(3,'REVIEW_STARTED','qa-agent'),
   ops_event(4,'QA_RECORDED','qa-agent',criteriaResults={k:'PASS' for k in task['acceptance']},criteriaEvidenceRefs={k:ops_refs for k in task['acceptance']}),
   ops_event(5,'APPROVAL_RECORDED','qa-agent',approvalId='approval-ops'),
   ops_event(6,'ACCEPTED','qa-agent',acceptanceRecordId='acceptance-ops')]
  tests.append(('ops-independent-dispatch-and-acceptance',validate({'events':ops_chain},sha,index,root),True))
  for kind in ('DISPATCHED','REVIEW_STARTED','QA_RECORDED','APPROVAL_RECORDED','ACCEPTED'):
   tests.append(('ops-self-'+kind,validate({'events':[dict(e,actorRole='coordinator') if e['eventType']==kind else e for e in ops_chain]},sha,index,root),False))
  qa_dispatch=dict(event(58,'QA-001','DISPATCHED','coordinator',dispatchRecordId='dispatch-qa'),evidenceRefs=[chain_ref('QA-001','dispatch_attachment',0)])
  reopened=dict(event(57,'UX-001','DEFECT_REOPENED','qa-agent'),evidenceRefs=[chain_ref('UX-001','defect_review',99)])
  unrelated=dict(event(58,'HISTORY-001','DISPATCHED','coordinator',dispatchRecordId='dispatch-history'),evidenceRefs=[chain_ref('HISTORY-001','dispatch_attachment',0)])
  tests.append(('accepted-chain-permits-next-dispatch',validate({'events':chain+[qa_dispatch]},sha,index,root),True))
  tests.append(('upstream-reopen-valid-event',validate({'events':chain+[reopened]},sha,index,root),True))
  tests.append(('upstream-reopen-blocks-transitive-dispatch',validate({'events':chain+[reopened,qa_dispatch]},sha,index,root),False))
  tests.append(('upstream-reopen-keeps-unrelated-dispatch',validate({'events':chain+[reopened,unrelated]},sha,index,root),True))
  for tid in sorted(PRODUCT_APPROVAL_TASKS):
   tests.append((tid+'-agent-not-product-owner',validate({'events':[dict(e,actorRole='research-agent') if e['taskId']==tid and e['eventType']=='APPROVAL_RECORDED' else e for e in chain]},sha,index,root),False))
   tests.append((tid+'-missing-product-evidence',validate({'events':[dict(e,evidenceRefs=[ref for ref in e['evidenceRefs'] if not any(x['evidenceId']==ref and x['kind']=='product_owner_approval' for x in index['evidence'])]) if e['taskId']==tid and e['eventType']=='APPROVAL_RECORDED' else e for e in chain]},sha,index,root),False))
  for kind in ('DISPATCHED','REVIEW_STARTED','ACCEPTED'):
   tests.append(('coordinator-self-'+kind,validate({'events':[dict(e,actorRole='coordinator') if e['taskId']=='VISUAL-BASELINE-001' and e['eventType']==kind else e for e in chain]},sha,index,root),False))
  ops_reopen=ops_event(7,'DEFECT_REOPENED','qa-agent')
  tests.append(('ops-independent-reopen',validate({'events':ops_chain+[ops_reopen]},sha,index,root),True))
  tests.append(('ops-self-reopen-rejected',validate({'events':ops_chain+[dict(ops_reopen,actorRole='coordinator')]},sha,index,root),False))
  tests.append(('no-events',validate({'events':[]},sha),True))
  failures=[]
  for label,problems,shouldpass in tests:
   passed=(not problems)==shouldpass
   print(('PASS' if passed else 'FAIL')+' '+label+(' | '+problems[0] if problems and not shouldpass else ''))
   if not passed:failures.append(label)
  return failures

def main():
 ap=argparse.ArgumentParser(description='Validate external task events; does not alter command package')
 ap.add_argument('--records',type=Path,help='external JSON export with {"events":[]}')
 ap.add_argument('--package-sha256',required=True,help='SHA256 of issued ZIP file')
 ap.add_argument('--evidence-index',type=Path,help='external JSON evidence register')
 ap.add_argument('--evidence-root',type=Path,help='directory containing evidence file copies')
 ap.add_argument('--self-test',action='store_true')
 a=ap.parse_args()
 if a.self_test:sys.exit(1 if examples(a.package_sha256) else 0)
 if not a.records:ap.error('--records required unless --self-test')
 try: payload=json.loads(a.records.read_text(encoding='utf8'))
 except (OSError,json.JSONDecodeError) as e:print('FAIL:',e);sys.exit(2)
 register=None
 if a.evidence_index:
  try:register=json.loads(a.evidence_index.read_text(encoding='utf8'))
  except (OSError,json.JSONDecodeError) as e:print('FAIL evidence register:',e);sys.exit(2)
 errors=validate(payload,a.package_sha256,register,a.evidence_root)
 if errors: print('FAIL: '+str(len(errors))+' violations');print('\n'.join(errors));sys.exit(1)
 print('PASS: event stream structure and dependency release conditions satisfied; this is not proof of real artifact authenticity')
if __name__=='__main__':main()
