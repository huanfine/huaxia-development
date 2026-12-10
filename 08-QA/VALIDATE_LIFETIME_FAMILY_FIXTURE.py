#!/usr/bin/env python3
"""TEST_ONLY. Abstract periods, invented people and policies; no historical or production claims."""
from copy import deepcopy
import json

def digest(x): return json.dumps(x,sort_keys=True,ensure_ascii=False)
def family():
    return dict(clock=0, people={'A':dict(born=-2,end=5,parents=[]),'B':dict(born=-1,end=7,parents=[])}, events=[], resource=10,fame=2, receipts={},used=[])

def sync(f,target,coverage):
    if target<f['clock']: return 'STALE'
    if target>coverage: return 'BLOCKED_HISTORY'
    # Explicit synthetic lifecycle inputs, not demographic generation.
    schedule=[(2,'birth','C'),(5,'death','A'),(7,'death','B')]
    for t,kind,p in schedule:
        if f['clock']<=t<target:
            if kind=='birth':
                assert p not in f['people'] and all(f['people'][a]['born']<t<f['people'][a]['end'] for a in ['A','B'])
                f['people'][p]=dict(born=t,end=12,parents=['A','B'])
            f['events'].append([t,kind,p])
    f['clock']=target
    return 'OK'

def enter(f,rid,actor,seed,trait='careful'):
    p=f['people'][actor]; assert p['born']<=f['clock']<p['end']
    # lifespan is frozen synthetic input, independent of real family death.
    return dict(id=rid,actor=actor,start=f['clock'],t=0,limit=8+seed%3,trait=trait,goal='learn',skill=0,trust=0,known=False,prepared=False,capacity=1,events=[],ended=False,pending=None,done=False,version=0)

def fact(r,kind,**data):
    r['events'].append(dict(id=len(r['events'])+1,t=r['t'],kind=kind,**data))

def step(r,coverage,choice=None):
    if r['ended']: return 'ENDED'
    if r['pending'] and choice not in ('prepare','direct'): return 'PENDING'
    if r['t']>=coverage: return 'BLOCKED_HISTORY'
    if r['pending']:
        if choice=='prepare' and not r['known']: return 'ILLEGAL'
        r['prepared']=choice=='prepare'; fact(r,'decision',choice=choice);r['pending']=None
    elif r['t']==2 and not r['done']:
        r['pending']={'version':r['version'],'options':['prepare','direct']}; return 'PENDING'
    elif r['t']<2:
        r['skill']+=1; r['known']=True; fact(r,'learn')
    elif r['t']==3:
        accepted=r['capacity']>0 and (r['prepared'] or r['trust']>0)
        if accepted: r['capacity']-=1;r['trust']+=1;r['done']=True
        else: r['trust']-=1
        r['goal']='serve' if accepted else 'recover';fact(r,'response',accepted=accepted)
    else:
        r['skill']+=1;fact(r,'daily',goal=r['goal'])
    r['t']+=1;r['version']+=1
    if r['t']>=r['limit']:
        r['ended']=True;fact(r,'natural_terminal',reason='synthetic_lifespan')
    return 'OK'

def play(r,choice,coverage=20):
    while not r['ended']:
        result=step(r,coverage,choice if r['pending'] else None)
        if result=='BLOCKED_HISTORY': break
        assert result in ('OK','PENDING'),result
    return r

def settle(f,r,policy):
    if not r['ended'] or not policy: return 'BLOCKED_DECISION'
    if r['id'] in f['receipts']: return f['receipts'][r['id']]
    key=r['actor']+':synthetic:cooperation'; grant=[3,1] if r['done'] and key not in f['used'] else [0,0]
    if grant!=[0,0]: f['used'].append(key)
    f['resource']+=grant[0];f['fame']+=grant[1];f['receipts'][r['id']]=grant
    return grant

def main():
    f=family(); a=enter(f,'A1','A',0); b=enter(f,'A2','A',0)
    play(a,'prepare');play(b,'direct');assert a['ended'] and b['ended'] and a['done'] and not b['done'] and a['goal']!=b['goal']
    assert f==family();print('PASS: autonomous periods, branching goal, automatic synthetic lifespan termination, domain isolation')
    r=enter(f,'A1','A',0);assert step(r,20)=='OK';r=json.loads(digest(r));play(r,'prepare');assert digest(r)==digest(a)
    print('PASS: deterministic serialized resume')
    c=enter(f,'C1','A',1);play(c,'prepare',4);assert not c['ended'] and c['t']==4;before=digest(c);assert step(c,4)=='BLOCKED_HISTORY' and digest(c)==before
    play(c,'prepare');assert c['ended'];print('PASS: missing coverage suspends without fabricated terminal; resumes')
    d=enter(f,'D1','A',0);d['capacity']=0;play(d,'prepare');assert not d['done'];print('PASS: independent NPC capacity still constrains prepared action')
    one=deepcopy(f);two=deepcopy(f);assert sync(one,8,8)=='OK';assert sync(two,2,8)=='OK';assert sync(two,5,8)=='OK';two=json.loads(digest(two));assert sync(two,8,8)=='OK';assert digest(one)==digest(two)
    assert len(one['people'])==3 and len(one['events'])==3;before=digest(one);assert sync(one,8,8)=='OK' and sync(one,7,8)=='STALE' and sync(one,9,8)=='BLOCKED_HISTORY' and digest(one)==before
    print('PASS: family half-open boundaries, birth/death retention, segmented sync and retry; stale/coverage rejection')
    assert a['start']==0 and a['ended'];assert settle(one,a,False)=='BLOCKED_DECISION';assert settle(one,a,True)==[3,1] and settle(one,a,True)==[3,1];assert settle(one,c,True)==[0,0] and one['resource']==13 and one['fame']==3
    assert one['clock']==8 and len(one['people'])==3;new=enter(one,'NEXT','C',0);assert new['start']==8 and not new['prepared']
    print('PASS: settlement against current family, repeat achievement and receipt idempotency; next generation entry')
    print('TEST_ONLY: no demographic probabilities, history, real lifespan, public verification, concurrency or gameplay balance validated')
# Separate synthetic household model: generated eligibility events, not historical rates.
def household(seed=1):
    return dict(clock=0,seed=seed,stock=6,people={
        'A':dict(age=3,life=9,parents=[],partner=None,alive=True,consent=True),
        'B':dict(age=3,life=10,parents=[],partner=None,alive=True,consent=True)},
        events=[],shortfall=0,births=0)

def roll(seed,t,key):
    import hashlib
    return int.from_bytes(hashlib.sha256(f'{seed}:{t}:{key}'.encode()).digest()[:8],'big')

def household_sync(h,target,coverage):
    if target<h['clock']: return 'STALE'
    if target>coverage: return 'BLOCKED_HISTORY'
    for t in range(h['clock'],target):
        people=h['people']
        def emit(kind,**kw): h['events'].append(dict(t=t,kind=kind,**kw))
        for k,p in sorted(people.items()):
            if p['alive'] and p['age']>=p['life']:
                p['alive']=False;emit('death',person=k)
                other=p['partner'];p['partner']=None
                if other is not None: people[other]['partner']=None
        living=[k for k,p in sorted(people.items()) if p['alive']]
        # Synthetic labor and consumption units, no currency or historical age mapping.
        workers=[k for k in living if 3<=people[k]['age']<7]
        income=2*len(workers);need=len(living);available=h['stock']+income
        used=min(available,need);h['stock']=available-used;h['shortfall']+=need-used
        emit('livelihood',income=income,need=need,used=used,shortfall=need-used)
        if h.get('multigeneration'):
            # Explicit synthetic scope: initial pair and one unrelated external
            # candidate for each later generation. No universal marriage policy.
            def ancestry(k):
                result=set()
                for parent in people[k]['parents']:
                    result.add(parent);result.update(ancestry(parent))
                return result
            def eligible(k):
                p=people[k]
                return p['alive'] and p['consent'] and 3<=p['age']<(20 if not p.get('member') else 7)
            pairs=[('A','B')]
            for k in sorted(people):
                p=people[k]
                if p.get('member') and p['parents']:
                    candidate='external-'+str(p['generation'])
                    if candidate in people: pairs.append((k,candidate))
            for x,y in pairs:
                if not (eligible(x) and eligible(y)): continue
                a,b=people[x],people[y]
                if x==y or x in ancestry(y) or y in ancestry(x) or ancestry(x)&ancestry(y): continue
                if a['partner'] is None and b['partner'] is None:
                    a['partner']=y;b['partner']=x;emit('union',pair=[x,y])
                elif a['partner']==y and b['partner']==x and h['stock']>=2:
                    # One birth per explicit pair for this bounded fixture.
                    if any(p['parents']==[x,y] for p in people.values()): continue
                    kid='child-'+str(a['generation']+1)
                    assert kid not in people
                    people[kid]=dict(age=0,life=10,parents=[x,y],partner=None,
                        alive=True,consent=True,member=True,generation=a['generation']+1,born=t)
                    h['stock']-=2;h['births']+=1;emit('birth',person=kid,parents=[x,y])
        else:
            # Only this predeclared unrelated synthetic pair is considered; no universal marriage rules.
            a,b=people['A'],people['B']
            if all(x['alive'] and x['consent'] and 3<=x['age']<7 for x in (a,b)):
                if a['partner'] is None and b['partner'] is None:
                    a['partner']='B';b['partner']='A';emit('union',pair=['A','B'])
                elif a['partner']=='B' and b['partner']=='A' and h['stock']>=2 and h['births']<2 and roll(h['seed'],t,'birth')%2==0:
                    # Birth is generated by the synthetic eligibility policy, not a dated fixture.
                    kid=f'child-{t}';assert kid not in people
                    people[kid]=dict(age=0,life=8+roll(h['seed'],t,kid)%3,parents=['A','B'],partner=None,alive=True,consent=False)
                    h['stock']-=2;h['births']+=1;emit('birth',person=kid,parents=['A','B'])
        for k in living: people[k]['age']+=1
        h['clock']=t+1
    return 'OK'

def verify_household():
    # Find a deterministic illustrative seed, never infer a historical probability.
    seed=next(s for s in range(100) if any(roll(s,t,'birth')%2==0 for t in (1,2,3)))
    a=household(seed);b=deepcopy(a)
    assert household_sync(a,12,12)=='OK'
    for t in (1,3,6,12):
        assert household_sync(b,t,12)=='OK';b=json.loads(digest(b))
    assert digest(a)==digest(b)
    assert any(e['kind']=='birth' for e in a['events']) and any(e['kind']=='death' for e in a['events'])
    assert a['stock']>=0 and all(e['used']<=e['need'] for e in a['events'] if e['kind']=='livelihood')
    assert all(all(q in a['people'] and q!=k for q in p['parents']) for k,p in a['people'].items())
    assert all(p['partner'] is None or a['people'][p['partner']]['partner']==k for k,p in a['people'].items())
    before=digest(a);assert household_sync(a,12,12)=='OK' and household_sync(a,11,12)=='STALE' and household_sync(a,13,12)=='BLOCKED_HISTORY' and digest(a)==before
    c=household(seed);c['people']['B']['consent']=False;household_sync(c,12,12);assert not any(e['kind'] in ('union','birth') for e in c['events'])
    d=household(seed);d['stock']=0;d['people']['A']['age']=7;d['people']['B']['age']=7;household_sync(d,1,1);assert d['stock']==0 and d['shortfall']==2
    print('PASS: generated synthetic union/birth/death, consent, resource conservation, unmet needs, retained ancestry, segmented replay, stale and coverage rejection')
    print('TEST_ONLY: fixed initial pair, synthetic periods and thresholds; no historical demographic inference, population equilibrium or production admission')

# Integrated synthetic life: state-derived opportunities, no dated story schedule.
def integrated(stock=2, need=1, trait='careful', contact=True, capacity=2, age=3, limit=8):
    return dict(t=0, stock=stock, need=need, trait=trait, contact=contact,
                capacity=capacity, age=age, limit=limit, known=False, skill=0,
                trust=0, supported=0, unmet=0, events=[], pending=None, ended=False)

def options(r):
    # Optional synthetic capacity boundary, not a production age policy.
    a=['rest'] if r.get('phase_test') and r['age']>=6 else ['work']
    if r['contact'] and not r['known']: a.append('inquire')
    if r['known'] and r['stock']>=2: a.append('study')
    if r['skill']>=2 and r['known']: a.append('request')
    # Pre-existing synthetic obligation; its terms survive capacity changes.
    c=r.get('phase_commitment')
    if c and c['status']=='OPEN' and r['t']<=c['due'] and r['stock']>=c['cost']:
        if c['kind']=='care' or 'work' in a: a.append('fulfill')
    # Optional isolated production slice: no historical yield or price claim.
    p=r.get('production_test')
    if p:
        if p['land'] and p['raw']>=1 and 'work' in a: a.append('farm')
        if p['facility'] and p['raw']>=1 and 'work' in a: a.append('process')
        if p['contact'] and p['raw']>=1 and p['counter_food']>=2: a.append('exchange')
    s=r.get('social_test')
    if s:
        if s['material'] and s['understood'] is None:
            if s['knowledgeRef'] is not None: a.append('interpret')
            if s['source_reachable']: a.append('consult')
        if s['knowledgeRef'] is not None and s['learner_reachable'] and not s['taught']:
            a.append('teach')
        if c and c['status']=='FULFILLED' and s['recipient_reachable'] and c['id'] not in s['heard']:
            a.append('inform')
        if s['recipient_reachable'] and not s['asked']: a.append('social_request')
    m=r.get('migration_test')
    if m:
        local=m['places'][m['location']]
        # Filter actual locality, not the shared scene template or displayed name.
        denied=set()
        if not local['work']: denied.update(('work','farm','process'))
        if not local['land']: denied.add('farm')
        if not local['facility']: denied.add('process')
        if not local['teacher']: denied.update(('inquire','study','request'))
        if not local['old_contacts']: denied.update(('consult','teach','inform','social_request','exchange'))
        if c and c.get('location')!=m['location']: denied.add('fulfill')
        a=[k for k in a if k not in denied]
        if 'work' not in a and 'rest' not in a: a.insert(0,'rest')
        if m['location']=='A' and m['authorized'] and m['reachable'] and r['stock']>=m['cost']:
            a.append('relocate')
    o=r.get('office_test')
    if o:
        local_ok=not m or m['location']==o['jurisdiction']
        applicable=o['scope'] is True and local_ok
        if applicable and o['authorized_recommender'] and o['eligible'] and o['opportunity_open'] and o['recommendation'] is None:
            a.append('seek_recommendation')
        if applicable and o['notice'] is not None and o['response'] is None:
            a.append('respond_notice')
            if o['decline_allowed']: a.append('decline_notice')
        if applicable and o['appointment'] is not None and r['t']<o['appointment']['expires'] and o['duty_open'] and not o['duty_done']:
            a.append('perform_duty')
    return a

def integrated_step(r, coverage, decision=None):
    if r['ended']: return 'ENDED'
    if r['t']>=coverage: return 'BLOCKED_HISTORY'
    a=options(r)
    # Opportunity cost arises from competing legal actions, not a fixed date.
    conflict=('study' in a and r['stock']<r['need']+3) or bool(r.get('support_contrast') and 'inquire' in a and 'work' in a)
    c=r.get('phase_commitment')
    conflict=conflict or bool(c and 'fulfill' in a and len(a)>1)
    p=r.get('production_test')
    conflict=conflict or bool(p and any(k in a for k in ('farm','process','exchange')) and len(a)>1)
    s=r.get('social_test')
    conflict=conflict or bool(s and len(a)>1)
    m=r.get('migration_test')
    conflict=conflict or bool(m and len(a)>1)
    o=r.get('office_test')
    conflict=conflict or bool(o and len(a)>1)
    if r['pending'] is None and conflict:
        if (s or m or o) and decision is not None: return 'ILLEGAL'
        r['pending']={'version':r['t'],'options':a}; return 'PENDING'
    if r['pending'] is not None:
        if decision is None: return 'PENDING'
        if decision.get('version')!=r['t'] or decision.get('action') not in a: return 'ILLEGAL'
        action=decision['action'];r['pending']=None
    elif decision is not None: return 'ILLEGAL'
    else:
        weights={'rest':-2,'work': 5 if r['stock']<r['need']+2 else 0,
                 'inquire':4,'study':3 if r['trait']=='careful' else 2,
                 'request':5 if r['supported']==0 else -1}
        action=max(a,key=lambda k:(weights[k],-a.index(k)))
    before=r['stock'];income=cost=0;accepted=None
    raw_before=counter_food_before=counter_raw_before=0
    raw_in=raw_out=raw_transfer=food_transfer=0
    if p:
        raw_before=p['raw'];counter_food_before=p['counter_food'];counter_raw_before=p['counter_raw']
    location_before=m['location'] if m else None
    if action=='seek_recommendation':
        accepted=o['recommender_willing']
        o['recommendation']=dict(event='E'+str(r['t']),accepted=accepted)
    elif action in ('respond_notice','decline_notice'):
        o['response']=dict(event='E'+str(r['t']),notice=o['notice']['id'],accepted=action=='respond_notice')
    elif action=='perform_duty':
        o['duty_done']=dict(event='E'+str(r['t']),appointment=o['appointment']['id'])
    elif action=='relocate':
        # One explicitly authorized synthetic arrival, not a historical travel engine.
        cost=m['cost'];m['location']='B';m['arrivals']+=1
    elif action=='work': income=3
    elif action=='farm':
        raw_out=1;raw_in=3;p['raw']+=raw_in-raw_out
    elif action=='process':
        raw_out=1;p['raw']-=raw_out;income=2
    elif action=='exchange':
        # A legal attempt can be refused independently. Only actual delivery moves both sides.
        accepted=p['willing']
        if accepted and p['delivery']:
            raw_transfer=1;food_transfer=2
            p['raw']-=raw_transfer;p['counter_raw']+=raw_transfer
            p['counter_food']-=food_transfer;income=food_transfer
    elif action=='fulfill':
        cost=c['cost'];c['status']='FULFILLED';c['resolvedAt']=r['t']
    elif action=='inquire': r['known']=True
    elif action=='study':
        cost=2
        if s:
            # Actual instruction is distinct from consent or a learning opportunity.
            accepted=s['teacher_willing']
            if accepted and s['instruction']:
                r['skill']+=1
                if s['knowledgeRef'] is None: s['knowledgeRef']='E'+str(r['t'])
        else: r['skill']+=1
    elif action=='interpret':
        s['understood']=dict(mode='self',source=s['knowledgeRef'])
    elif action=='consult':
        accepted=s['source_willing']
        if accepted: s['understood']=dict(mode='consult',source=s['materialRef'])
    elif action=='teach':
        accepted=s['learner_willing']
        if accepted and s['teaching_delivery']:
            s['taught']=True
            s['learnerKnowledge']=dict(source=s['knowledgeRef'],event='E'+str(r['t']))
    elif action=='inform':
        # This optional test channel delivers immediately on a committed action;
        # original evidence is the fulfilled commitment, never the narration.
        if s['message_delivery']:
            s['heard'][c['id']]=dict(source=c['id'],event='E'+str(r['t']))
    elif action=='social_request':
        s['asked']=True
        # Local deterministic policy substitute: credit changes consideration,
        # but cannot override current capacity or the recipient's own willingness.
        accepted=s['recipient_willing'] and s['recipient_capacity']>0 and bool(s['heard'])
        s['response']='ACCEPTED' if accepted else 'REFUSED'
    elif action=='request':
        accepted=r['capacity']>0
        if accepted: r['capacity']-=1;r['supported']+=1;r['trust']+=1
        else: r['trust']-=1
    available=before+income-cost;used=min(available,r['need']);r['stock']=available-used;r['unmet']+=r['need']-used
    r['events'].append(dict(t=r['t'],action=action,before=before,income=income,cost=cost,used=used,after=r['stock'],accepted=accepted))
    if p:
        r['events'][-1].update(raw_before=raw_before,raw_in=raw_in,raw_out=raw_out,
            raw_transfer=raw_transfer,raw_after=p['raw'],food_transfer=food_transfer,
            counter_food_before=counter_food_before,counter_food_after=p['counter_food'],
            counter_raw_before=counter_raw_before,counter_raw_after=p['counter_raw'])
    if s:
        r['events'][-1].update(eventId='E'+str(r['t']),knowledgeRef=s['knowledgeRef'],
            understood=deepcopy(s['understood']),heard=deepcopy(s['heard']),
            learnerKnowledge=deepcopy(s['learnerKnowledge']),socialResponse=s['response'])
    if m:
        r['events'][-1].update(locationBefore=location_before,locationAfter=m['location'])
    if o:
        r['events'][-1].update(recommendation=deepcopy(o['recommendation']),
            notice=deepcopy(o['notice']),officeResponse=deepcopy(o['response']),
            appointment=deepcopy(o['appointment']),dutyDone=deepcopy(o['duty_done']))
    if c and c['status']=='OPEN' and r['t']==c['due']:
        c['status']='BREACHED';c['resolvedAt']=r['t']
    if c:
        r['events'][-1]['commitmentRef']=c['id']
        r['events'][-1]['commitmentStatus']=c['status']
    r['t']+=1;r['age']+=1
    if r['age']>=r['limit']:
        r['ended']=True
        if r.get('phase_commitment'):
            # Freeze the actual status; do not invent fulfillment or overdue breach.
            r['terminal_evidence']=dict(t=r['t'],age=r['age'],reason='synthetic_lifespan',
                commitment=deepcopy(c),eventCount=len(r['events']))
    return 'OK'

def integrated_play(r, policy, coverage=20):
    while not r['ended']:
        result=integrated_step(r,coverage)
        if result=='BLOCKED_HISTORY': break
        if result=='PENDING':
            a=r['pending']['options'];action=policy if policy in a else a[0]
            assert integrated_step(r,coverage,dict(version=r['t'],action=action))=='OK'
        else: assert result=='OK'
    return r

def verify_integrated():
    profiles=[dict(stock=2,need=1),dict(stock=6,need=2),dict(stock=0,need=3),dict(contact=False),dict(stock=20,capacity=0),dict(stock=20,age=5,limit=11)]
    outcomes=[]
    for i,profile in enumerate(profiles):
        for policy in ('work','study'):
            r=integrated_play(integrated(**profile),policy);assert r['ended']
            assert all(e['before']+e['income']-e['cost']-e['used']==e['after']>=0 for e in r['events'])
            assert digest(r)==digest(integrated_play(integrated(**profile),policy))
            if not profile.get('contact',True): assert not any(e['action'] in ('study','request') for e in r['events'])
            if profile.get('capacity')==0: assert r['supported']==0
            outcomes.append((i,policy,r['skill'],r['unmet'],r['supported']))
    assert len({tuple(x[2:]) for x in outcomes})>=3
    r=integrated(stock=3);assert integrated_step(r,20)=='OK';assert integrated_step(r,20)=='PENDING'
    before=digest(r);assert integrated_step(r,20,dict(version=-1,action='study'))=='ILLEGAL' and digest(r)==before
    resumed=json.loads(before);assert digest(integrated_play(r,'study'))==digest(integrated_play(resumed,'study'))
    r=integrated(stock=6,limit=12);integrated_play(r,'study',2);before=digest(r);assert integrated_step(r,2)=='BLOCKED_HISTORY' and digest(r)==before;integrated_play(r,'study');assert r['ended']
    # Settlement uses the existing isolated family policy, not local wealth conversion.
    f=family();base=digest(f);r=integrated_play(integrated(stock=20,limit=14),'study');assert digest(f)==base
    receipt=dict(id='INTEGRATED',actor='A',ended=r['ended'],done=r['supported']>0)
    assert settle(f,receipt,False)=='BLOCKED_DECISION' and digest(f)==base
    grant=settle(f,receipt,True);assert grant==[3,1];assert settle(f,receipt,True)==grant
    assert settle(f,dict(receipt,id='REPEAT'),True)==[0,0]
    print('PASS: 12 integrated life runs, deterministic replay, conservation, differentiated outcomes, stale decision, coverage pause, isolated settlement')
    print('TEST_ONLY integrated outcomes:',json.dumps(outcomes))

# Integrated opportunity recovery fixture; synthetic scope and resources only.
def verify_opportunities():
    from pathlib import Path
    import runpy
    root=Path(__file__).resolve().parents[1]
    ns=runpy.run_path(str(root/'09-REFERENCES/SIMULATION_KNOWLEDGE_CONSTRAINTS/VALIDATE_SOCIAL_CONSTRAINTS.py'))
    samples={s['sampleId']:s for s in ns['samples']}; evaluate=ns['evaluate']
    def simulate(policy, *, contact=True, willing=True, scope=True, capacity=2, work=True, coverage=12, saved=None, deliver=True, transition=None, institution=None):
        r=deepcopy(saved) if saved is not None else dict(t=0,stock=0,need=3,known=False,asked=False,response=None,aid=0,npc_stock=capacity,skill=0,unmet=0,events=[],prompts=[],ended=False)
        while r['t']<coverage and not r['ended']:
            t=r['t']; before=r['stock']; npc_before=r['npc_stock']; income=cost=transfer=0
            # Optional frozen synthetic scope transition; no historical date claim.
            if transition is not None:
                if 'context' not in r:
                    r['context']=dict(config=deepcopy(transition),scope=True,known_scope=True,changes=[])
                ctx=r['context'];assert ctx['config']==transition
                if t==transition['at']:
                    ctx['scope']=transition['scope'];ctx['changes'].append(dict(t=t,kind='scope_changed'))
                if t==transition['notice']:
                    ctx['known_scope']=ctx['scope'];ctx['changes'].append(dict(t=t,kind='notice_received'))
            def legal(sid,conditions,stage='implementation'):
                effective=r['context']['scope'] if transition is not None and sid=='HS-03' else scope
                return evaluate(samples[sid],conditions,test_mode=True,scope_match=effective,stage=stage)=='TEST_OPPORTUNITY_ONLY'
            # HS-08 is an isolated institutional alternative using the same action budget.
            if institution is not None and 'institution' not in r:
                r['institution']=dict(config=deepcopy(institution),application='NONE',performed=0)
            if institution is not None:
                inst=r['institution'];assert inst['config']==institution
                cond=dict(program_active=institution['active'],jurisdiction_valid=institution['jurisdiction'],work_capacity=institution['capacity'],admission_confirmed=inst['application']=='ACCEPTED')
                def institutional_gate(stage):
                    return evaluate(samples['HS-08'],cond,test_mode=True,scope_match=institution['scope'],stage=stage)=='TEST_OPPORTUNITY_ONLY'
            # Discover a pre-existing contact; discovery never creates the contact or its resources.
            actions=['rest']
            if legal('HS-06',dict(work_opportunity=work,work_capacity=True,time_available=True)): actions.append('work')
            if contact and not r['known']: actions.append('inquire')
            if r['known'] and not r['asked'] and legal('HS-03',dict(intermediary_reachable=contact,time_available=True),stage='request'): actions.append('request')
            if r['response']=='accepted' and r['aid']==0 and r['skill']==0 and deliver and r['npc_stock']>=2 and legal('HS-03',dict(intermediary_reachable=contact,intermediary_accepts=True,time_available=True)): actions.append('receive')
            if r['known'] and legal('HS-03',dict(intermediary_reachable=contact,intermediary_accepts=r['response']=='accepted',time_available=True)) and r['aid']>0: actions.append('study')
            if institution is not None:
                if inst['application']=='NONE' and institutional_gate('request'): actions.append('apply_institution')
                if inst['application']=='ACCEPTED' and inst['performed']==0 and institutional_gate('implementation') and institution['delivery']: actions.append('perform_institution')
            # A material new opportunity is surfaced once; repeated ordinary labor is not a prompt.
            if institution is not None and policy in ('institution','institution_explore') and 'apply_institution' in actions: action='apply_institution'
            elif institution is not None and policy in ('institution','institution_explore') and 'perform_institution' in actions: action='perform_institution'
            elif 'inquire' in actions and 'work' in actions and not any(x['id']=='contact' for x in r['prompts']):
                r['prompts'].append(dict(id='contact',t=t,options=['work','inquire']))
                action='inquire' if policy in ('explore','institution_explore') else 'work'
            elif 'request' in actions: action='request'
            elif 'receive' in actions: action='receive'
            elif 'study' in actions: action='study'
            elif 'work' in actions: action='work'
            else: action='rest'
            if action=='work': income=3
            elif action=='apply_institution': inst['application']='ACCEPTED' if institution['accepts'] else 'REFUSED'
            elif action=='perform_institution': inst['performed']+=1
            elif action=='inquire': r['known']=True
            elif action=='request':
                r['asked']=True
                # Acceptance records a response, not a transfer or learning result.
                r['response']='accepted' if willing and r['npc_stock']>=2 else 'refused'
            elif action=='receive':
                transfer=2;r['npc_stock']-=transfer;r['aid']+=1
            elif action=='study': r['aid']-=1;r['skill']+=1
            available=before+income+transfer-cost;used=min(available,r['need'])
            r['stock']=available-used;r['unmet']+=r['need']-used
            r['events'].append(dict(t=t,action=action,before=before,income=income,transfer=transfer,cost=cost,used=used,after=r['stock'],npc_before=npc_before,npc_after=r['npc_stock']))
            if institution is not None:
                r['events'][-1]['institution_application']=inst['application']
                r['events'][-1]['institution_performed']=inst['performed']
                r['events'][-1]['institution_options']=[a for a in actions if a.endswith('_institution')]
            if transition is not None:
                ctx=r['context'];event=r['events'][-1]
                event['objective_scope']=ctx['scope'];event['known_scope']=ctx['known_scope']
                event['legal_actions']=actions[:]
                # Diagnostic is private fixture evidence, not the player's projection.
                event['transition_guard']='NONE'
                if r['response']=='accepted' and r['skill']==0 and ctx['scope'] is not True:
                    event['transition_guard']='BLOCKED_TRANSITION_POLICY'
            r['t']+=1;r['ended']=r['t']==8
        return r
    a=simulate('explore');b=simulate('work')
    assert a['ended'] and b['ended'] and a['skill']==1 and b['skill']==0 and a['unmet']>b['unmet']
    for kwargs in [dict(),dict(contact=False),dict(willing=False),dict(scope=False),dict(capacity=0),dict(work=False)]:
        for policy in ('explore','work'):
            r=simulate(policy,**kwargs)
            assert r['ended'] and len(r['prompts'])<=1 and sum(e['action']=='request' for e in r['events'])<=1
            assert all(e['before']+e['income']+e['transfer']-e['cost']-e['used']==e['after']>=0 and e['npc_before']-e['transfer']==e['npc_after']>=0 for e in r['events'])
            if kwargs: assert r['skill']==0
            if not kwargs.get('scope',True): assert not any(e['action']=='request' for e in r['events'])
            if not kwargs.get('willing',True) and policy=='explore':
                assert any(e['action']=='request' for e in r['events']) and not any(e['transfer'] for e in r['events'])
            if not kwargs.get('work',True) or not kwargs.get('scope',True): assert not any(e['income'] for e in r['events'])
            assert digest(r)==digest(simulate(policy,**kwargs))
            partial=simulate(policy,coverage=2,**kwargs)
            assert digest(r)==digest(simulate(policy,saved=json.loads(digest(partial)),**kwargs))
    accepted=simulate('explore',coverage=2)
    assert accepted['response']=='accepted' and accepted['aid']==accepted['skill']==0
    assert not any(e['transfer'] for e in accepted['events'])
    restored=json.loads(digest(accepted))
    blocked=simulate('explore',saved=restored,deliver=False)
    assert blocked['response']=='accepted' and blocked['skill']==0 and not any(e['transfer'] for e in blocked['events'])
    lost_contact=simulate('explore',saved=restored,contact=False)
    assert lost_contact['skill']==0 and not any(e['transfer'] for e in lost_contact['events'])
    resumed=simulate('explore',saved=restored,willing=False)
    assert resumed['skill']==1 and sum(e['transfer'] for e in resumed['events'])==2
    assert [e['action'] for e in resumed['events']].count('receive')==1
    delivered=simulate('explore',coverage=3)
    assert delivered['aid']==1 and delivered['skill']==0
    assert digest(a)==digest(simulate('explore',saved=json.loads(digest(delivered))))
    print('PASS: 12 opportunity trajectories plus accepted/unfulfilled, lost contact and restored delivery contrasts; TEST_ONLY')
    print('TEST_ONLY recovery contrast:',[(x['skill'],x['unmet'],len(x['prompts'])) for x in (a,b)])
    # Dynamic scope affects only the dependent opportunity; ordinary labor remains legal.
    for changed in ('OUTSIDE',None):
        cfg=dict(at=2,scope=changed,notice=4)
        full=simulate('explore',transition=cfg)
        partial=simulate('explore',coverage=2,transition=cfg)
        assert partial['response']=='accepted' and partial['aid']==partial['skill']==0
        resumed=simulate('explore',saved=json.loads(digest(partial)),transition=cfg)
        assert digest(full)==digest(resumed)
        assert full['events'][:2]==partial['events']
        assert full['response']=='accepted' and full['skill']==0
        assert full['npc_stock']==2 and not any(e['transfer'] for e in full['events'])
        assert full['events'][2]['objective_scope']==changed
        assert full['events'][2]['known_scope'] is True
        assert full['events'][4]['known_scope']==changed
        assert all('receive' not in e['legal_actions'] and 'work' in e['legal_actions'] for e in full['events'][2:])
        assert all(e['transition_guard']=='BLOCKED_TRANSITION_POLICY' for e in full['events'][2:])
        assert [x['kind'] for x in full['context']['changes']]==['scope_changed','notice_received']
    same=simulate('explore',transition=dict(at=2,scope=True,notice=4))
    assert same['skill']==a['skill']==1 and same['npc_stock']==a['npc_stock']
    assert [e['action'] for e in same['events']]==[e['action'] for e in a['events']]
    print('PASS: dynamic synthetic scope, delayed knowledge, accepted obligation retained, unrelated work, boundary replay; TEST_ONLY')
    # Explicit synthetic institution: no historical wages, rent or exit policy.
    cfg=dict(active=True,jurisdiction=True,capacity=True,scope=True,accepts=True,delivery=True)
    def institutional(config,**kw):
        return simulate('institution',contact=False,institution=config,**kw)
    success=institutional(cfg);pending=institutional(cfg,coverage=1)
    assert pending['institution']['application']=='ACCEPTED' and pending['institution']['performed']==0
    assert pending['events'][0]['income']==pending['events'][0]['transfer']==0
    assert success['institution']['performed']==1
    assert [e['action'] for e in success['events'][:2]]==['apply_institution','perform_institution']
    assert success['events'][1]['income']==success['events'][1]['transfer']==0
    assert digest(success)==digest(institutional(cfg,saved=json.loads(digest(pending))))
    for change in (dict(active=False),dict(jurisdiction=False),dict(capacity=False),dict(scope='OUTSIDE'),dict(scope=None),dict(accepts=False),dict(delivery=False)):
        altered={**cfg,**change};r=institutional(altered)
        assert r['institution']['performed']==0
        expected='REFUSED' if 'accepts' in change else 'ACCEPTED' if 'delivery' in change else 'NONE'
        assert r['institution']['application']==expected
        assert any(e['action']=='work' for e in r['events'])
        assert all(e['before']+e['income']+e['transfer']-e['cost']-e['used']==e['after']>=0 for e in r['events'])
        assert sum(e['action']=='apply_institution' for e in r['events'])<=1
        cut=institutional(altered,coverage=1)
        assert digest(r)==digest(institutional(altered,saved=json.loads(digest(cut))))
    ordinary=simulate('work',contact=False,institution=cfg)
    assert ordinary['institution']['application']=='NONE' and ordinary['institution']['performed']==0
    assert ordinary['unmet']<success['unmet']
    print('PASS: HS-08 synthetic institutional request, independent admission, performance, scope negatives, time competition and replay')
    # Combined existing paths, not a new executor: institutional participation,
    # learning request, ordinary livelihood, and a delayed scope notice compete
    # for the same eight synthetic time slots.
    combined_cfg=dict(at=4,scope='OUTSIDE',notice=6)
    combined=simulate('institution_explore',institution=cfg,transition=combined_cfg)
    assert [e['action'] for e in combined['events'][:4]]==['apply_institution','perform_institution','inquire','request']
    assert combined['institution']['performed']==1 and combined['response']=='accepted'
    assert combined['skill']==0 and combined['npc_stock']==2
    assert all(e['action']=='work' for e in combined['events'][4:])
    assert combined['events'][4]['known_scope'] is True and combined['events'][6]['known_scope']=='OUTSIDE'
    assert all(e['transition_guard']=='BLOCKED_TRANSITION_POLICY' for e in combined['events'][4:])
    unchanged=simulate('institution_explore',institution=cfg,transition=dict(at=4,scope=True,notice=6))
    assert unchanged['skill']==1 and unchanged['institution']['performed']==1
    assert sum(e['transfer'] for e in unchanged['events'])==2
    assert len(combined['events'])==len(unchanged['events'])==8
    for scope in ('OUTSIDE',None,True):
        config=dict(at=4,scope=scope,notice=6)
        full=simulate('institution_explore',institution=cfg,transition=config)
        assert all(e['before']+e['income']+e['transfer']-e['cost']-e['used']==e['after']>=0 and e['npc_before']-e['transfer']==e['npc_after']>=0 for e in full['events'])
        for boundary in range(1,8):
            partial=simulate('institution_explore',institution=cfg,transition=config,coverage=boundary)
            assert digest(full)==digest(simulate('institution_explore',institution=cfg,transition=config,saved=json.loads(digest(partial))))
    print('PASS: combined synthetic institution, learning, livelihood and delayed scope boundary; 21 recovery contrasts; no actual appointment or historical admission')


if __name__=='__main__':
    main();verify_household();verify_integrated();verify_opportunities()

# Isolated policy tests: no production rights, no historical numerical claims.
def verify_diverse_results_and_entry():
    import random
    def draw(pool, seed, count):
        return random.Random(seed).sample(sorted(set(pool)), min(count,len(set(pool))))
    pool=['A','B','C','D','E']; candidates=draw(pool,19,3)
    assert len(candidates)==len(set(candidates))==3 and candidates==draw(pool,19,3)
    assert draw([],19,3)==[] and len(draw(['A'],19,3))==1
    def confirm(chosen,revision): return revision==4 and chosen in candidates
    assert all(confirm(a,4) for a in candidates) and not confirm('Z',4) and not confirm(candidates[0],3)
    def life(willing, capacity, explore):
        stock=0; npc=capacity; unmet=0; fulfilled=0; skill=0; history=[]
        for t in range(8):
            before=stock; nb=npc; earned=3; transfer=0; learned=0
            if explore and t==0: earned=0
            if explore and t==1 and willing and npc>=4: transfer=4; npc-=4
            if explore and t==2 and willing and capacity>=4: earned=0; learned=1
            used=min(3,stock+earned+transfer); stock+=earned+transfer-used; unmet+=3-used; fulfilled+=used==3;skill+=learned
            assert stock>=0 and npc>=0 and before+earned+transfer-used==stock and nb-transfer==npc
            history.append((t,earned,transfer,used,learned))
        return dict(unmet=unmet,fulfilled=fulfilled,skill=skill,history=history)
    a=life(True,4,True); b=life(True,4,False); c=life(False,4,True); d=life(True,0,True)
    assert a['skill']==1 and a['unmet']==3 and b['unmet']==0 and b['fulfilled']==8
    assert c['skill']==d['skill']==0 and not any(e[2] for e in c['history']+d['history'])
    # Different objective classes, independent eligibility and fact deduplication.
    f=dict(resource=10,fame=2,used=set(),facts=set(),receipts={})
    def grant(run,actor,season,achievements,allowed=True):
        if not allowed:return 'BLOCKED_DECISION'
        if run in f['receipts']:return f['receipts'][run]
        delta=[0,0]
        for cls,fact in achievements:
            key=(actor,season,cls)
            if cls not in ('care','study','cooperation','livelihood') or key in f['used'] or (actor,season,fact) in f['facts']:continue
            f['used'].add(key);f['facts'].add((actor,season,fact));delta[0]+=2;delta[1]+=1
        f['resource']+=delta[0];f['fame']+=delta[1];f['receipts'][run]=delta;return delta
    assert grant('blocked','A','S',[('care','F1')],False)=='BLOCKED_DECISION' and f['resource']==10
    assert grant('R1','A','S',[('care','F1'),('cooperation','F1')])==[2,1]
    assert grant('R1','A','S',[])==[2,1] and f['resource']==12
    assert grant('R2','A','S',[('care','F2'),('study','F3')])==[2,1]
    assert grant('R3','A','S',[('study','F4')])==[0,0] and f['resource']==14
    print('PASS: candidate sampling, stale/noncandidate rejection, 4 synthetic opportunity paths, finite transfer and multi-class grant deduplication')
    print('TEST_ONLY paths (skill, unmet, fulfilled):',[(x['skill'],x['unmet'],x['fulfilled']) for x in (a,b,c,d)])

if __name__=='__main__': verify_diverse_results_and_entry()


# Exercise the same integrated reducer at a synthetic life boundary.
def verify_phase_continuity():
    r=integrated(stock=5, age=5, limit=8)
    r.update(phase_test=True, known=True, skill=2, trust=1, need=2)
    f=family(); frozen_family=digest(f)
    assert 'work' in options(r) and 'study' in options(r)
    assert integrated_step(r,20)=='OK'
    assert r['age']==6 and r['t']==1 and not r['ended']
    assert 'work' not in options(r) and r['known'] and r['skill']==2
    assert r['need']==2 and r['trust']==2 and r['supported']==1
    control=deepcopy(r); control['phase_test']=False
    assert 'work' in options(control)
    saved=json.loads(digest(r))
    assert integrated_step(saved,1)=='BLOCKED_HISTORY' and digest(saved)==digest(r)
    assert integrated_step(r,20)==integrated_step(saved,20)=='PENDING'
    before=digest(saved)
    assert integrated_step(saved,20,dict(version=0,action='work'))=='ILLEGAL'
    assert integrated_step(saved,20,dict(version=1,action='work'))=='ILLEGAL'
    assert digest(saved)==before
    saved=json.loads(digest(saved))
    assert digest(integrated_play(r,'study'))==digest(integrated_play(saved,'study'))
    assert r['ended'] and r['age']==8
    assert all(e['action']!='work' for e in r['events'] if e['t']>=1)
    before=digest(r)
    assert integrated_step(r,20)=='ENDED' and digest(r)==before
    assert digest(f)==frozen_family
    print('PASS: synthetic capacity boundary, knowledge and needs continuity, stale and illegal action rejection, pending resume, terminal immutability')

if __name__=='__main__': verify_phase_continuity()


# TEST_ONLY: one pre-existing obligation across the same capacity boundary.
# Care and labor are abstract legal-action classes, not historical age rules.
def verify_phase_commitment():
    def start(kind):
        r=integrated(stock=8,age=5,limit=8)
        r.update(phase_test=True,need=2,phase_commitment=dict(
            id='C1',kind=kind,due=1,cost=1,status='OPEN'))
        assert integrated_step(r,20)=='PENDING'
        assert integrated_step(r,20,dict(version=0,action='work'))=='OK'
        assert r['age']==6 and r['phase_commitment']['status']=='OPEN'
        assert r['phase_commitment']['id']=='C1' and r['phase_commitment']['due']==1
        assert r['need']==2
        return r
    a=start('care');b=start('labor')
    assert 'fulfill' in options(a) and 'fulfill' not in options(b)
    saved=json.loads(digest(a));assert integrated_step(saved,1)=='BLOCKED_HISTORY'
    assert digest(saved)==digest(a)
    assert integrated_step(a,20)==integrated_step(saved,20)=='PENDING'
    before=digest(saved)
    assert integrated_step(saved,20,dict(version=0,action='fulfill'))=='ILLEGAL'
    assert digest(saved)==before
    for r in (a,saved):
        assert integrated_step(r,20,dict(version=1,action='fulfill'))=='OK'
        assert r['phase_commitment']['status']=='FULFILLED'
        assert r['events'][-1]['cost']==1
        assert r['events'][-1]['commitmentRef']=='C1'
    assert digest(a)==digest(saved)
    before=digest(b)
    assert integrated_step(b,20,dict(version=1,action='fulfill'))=='ILLEGAL'
    assert digest(b)==before
    assert integrated_step(b,20)=='OK'
    assert b['phase_commitment']['status']=='BREACHED'
    assert b['events'][-1]['cost']==0 and b['phase_commitment']['resolvedAt']==1
    for r in (a,b):
        assert 'fulfill' not in options(r)
        assert integrated_step(r,20)=='OK' and r['ended']
        assert all(e['before']+e['income']-e['cost']-e['used']==e['after']>=0 for e in r['events'])
    assert a['phase_commitment']['status']=='FULFILLED' and b['phase_commitment']['status']=='BREACHED'
    print('PASS: synthetic cross-phase obligation retention, feasible fulfillment vs capacity loss, deadline and replay, no duplicate fulfillment')

if __name__=='__main__': verify_phase_commitment()


# TEST_ONLY: bind terminal and settlement evidence to the same integrated trajectory.
def verify_terminal_feedback():
    def start(due):
        r=integrated(stock=8,age=5,limit=7)
        r.update(phase_test=True,need=2,phase_commitment=dict(
            id='C1',kind='care',due=due,cost=1,status='OPEN'))
        return r
    def advance(r,action):
        assert integrated_step(r,20)=='PENDING'
        assert integrated_step(r,20,dict(version=r['t'],action=action))=='OK'
    def evidence(rid,r):
        # Local fixture adapter, not a trusted verification service or schema.
        terminal=r.get('terminal_evidence')
        if not r['ended'] or not terminal: return None
        assert terminal['eventCount']==len(r['events'])
        c=terminal['commitment']
        achieved=any(e['action']=='fulfill' and e['commitmentRef']==c['id']
                     and e['commitmentStatus']=='FULFILLED' and e['cost']==c['cost']
                     for e in r['events'])
        assert achieved==(c['status']=='FULFILLED')
        return dict(id=rid,actor='A',ended=True,done=achieved)
    f=family();initial=digest(f)
    a=start(1);b=start(1);c=start(5)
    for r in (a,b,c):
        advance(r,'work')
        assert evidence('PRE',r) is None
        assert digest(f)==initial
    frozen=digest(a)
    assert integrated_step(a,1)=='BLOCKED_HISTORY' and digest(a)==frozen
    saved=json.loads(frozen)
    advance(a,'fulfill');advance(saved,'fulfill')
    advance(b,'rest');advance(c,'rest')
    assert digest(saved)==digest(a)
    assert [r['terminal_evidence']['commitment']['status'] for r in (a,b,c)]==['FULFILLED','BREACHED','OPEN']
    # World evolves independently before the old run is settled.
    assert sync(f,8,8)=='OK';family_facts=digest([f['clock'],f['people'],f['events']])
    base=digest(f)
    grant=evidence('TERMINAL-A',a)
    assert settle(f,grant,False)=='BLOCKED_DECISION' and digest(f)==base
    assert settle(f,grant,True)==[3,1]
    assert settle(f,evidence('TERMINAL-A',saved),True)==[3,1]
    assert settle(f,evidence('TERMINAL-B',b),True)==[0,0]
    assert settle(f,evidence('TERMINAL-C',c),True)==[0,0]
    assert settle(f,evidence('REPEAT-A',a),True)==[0,0]
    assert f['resource']==13 and f['fame']==3
    assert digest([f['clock'],f['people'],f['events']])==family_facts
    for r in (a,b,c):
        before=digest(r)
        assert integrated_step(r,20)=='ENDED' and digest(r)==before
    assert enter(f,'NEXT','C',0)['start']==8
    print('PASS: terminal evidence with fulfilled, overdue and open obligations; isolated settlement, retry and next entry')

if __name__=='__main__': verify_terminal_feedback()


# TEST_ONLY: same household reducer, bounded three-generation contrast.
def verify_multigeneration():
    def start():
        h=household();h.update(multigeneration=True,stock=100)
        for p in h['people'].values(): p.update(member=True,generation=0,born=-3)
        # Both external candidates exist from the initial test snapshot;
        # their own age/consent gates govern access, never sibling pairing.
        for g,born in ((1,0),(2,0)):
            h['people']['external-'+str(g)]=dict(age=-born,life=20,parents=[],
                partner=None,alive=True,consent=True,member=False,generation=g,born=born)
        return h
    a=start();b=deepcopy(a)
    assert household_sync(a,16,16)=='OK'
    for t in (1,4,7,11,16):
        assert household_sync(b,t,16)=='OK';b=json.loads(digest(b))
    assert digest(a)==digest(b)
    assert all('child-'+str(g) in a['people'] for g in (1,2,3))
    assert a['people']['child-3']['parents']==['child-2','external-2']
    assert not a['people']['A']['alive'] and not a['people']['B']['alive']
    assert a['people']['child-1']['parents']==['A','B']
    assert sum(p['member'] for p in a['people'].values())==5
    assert all(p['parents']==[] or all(a['people'][q]['born']<p['born'] for q in p['parents']) for p in a['people'].values())
    assert len({e['person'] for e in a['events'] if e['kind']=='birth'})==a['births']==3
    assert a['stock']==100+sum(e['income']-e['used'] for e in a['events'] if e['kind']=='livelihood')-2*a['births']
    before=digest(a)
    assert household_sync(a,16,16)=='OK' and household_sync(a,15,16)=='STALE'
    assert household_sync(a,17,16)=='BLOCKED_HISTORY' and digest(a)==before
    c=start();c['people']['external-1']['consent']=False
    assert household_sync(c,16,16)=='OK'
    assert 'child-1' in c['people'] and 'child-2' not in c['people']
    assert not any(e['kind']=='union' and 'external-1' in e['pair'] for e in c['events'])
    print('PASS: bounded multigeneration household, retained ancestry, consent, member projection, conservation, segmented replay and retry')
    print('TEST_ONLY: explicit external candidate schedule, abstract age and high initial stock; no population equilibrium or historical admission')

if __name__=='__main__': verify_multigeneration()


# TEST_ONLY: local transaction/causal-consumption contrast. Not a production
# entry implementation, public score system or economy/balance trial.
def verify_cross_run_support():
    # Use the unified prototype reward values; the support price is a local
    # test input only, not an approved production or cross-module price.
    import random
    f=family()
    f.update(revision=0,entry_receipts={},score=0)
    def grant(rid,r,actor,allowed):
        if not r['ended'] or not allowed: return 'BLOCKED_DECISION'
        if rid in f['receipts']: return f['receipts'][rid]
        # Actual committed study result, not request acceptance or stock.
        achieved=any(e['action']=='study' and e['cost']==2 for e in r['events'])
        key=actor+':synthetic:study'
        delta=[2,1] if achieved and key not in f['used'] else [0,0]
        if delta!=[0,0]:
            f['used'].append(key);f['resource']+=2;f['fame']+=1;f['score']+=1
        f['receipts'][rid]=delta;f['revision']+=1
        return delta
    # Initial life uses the existing reducer and real study actions.
    first=integrated_play(integrated(stock=8,limit=10),'study')
    assert first['ended'] and first['skill']>0
    before=digest(f)
    assert grant('FIRST',first,'A',False)=='BLOCKED_DECISION' and digest(f)==before
    assert grant('FIRST',first,'A',True)==[2,1]
    assert f['resource']==12 and f['score']==1
    def entry(rid,actor,revision,support,approved=True,contact=True):
        fingerprint=[actor,revision,support,contact]
        if rid in f['entry_receipts']:
            receipt=f['entry_receipts'][rid]
            return deepcopy(receipt['run']) if receipt['fingerprint']==fingerprint else 'CONFLICT'
        if revision!=f['revision']: return 'STALE'
        pool=sorted(k for k,v in f['people'].items() if v['born']<=f['clock']<v['end'])
        candidates=random.Random(17).sample(pool,min(3,len(pool)))
        if actor not in candidates: return 'INELIGIBLE'
        cost=2 if support else 0
        if support and (not approved or not contact): return 'BLOCKED_SUPPORT'
        if f['resource']<cost: return 'INSUFFICIENT'
        # Single in-memory commit, including frozen entry and consumption.
        # No earlier Run or family score is altered.
        run=integrated(stock=1+cost,need=1,contact=contact,capacity=0,limit=10)
        run.update(entry_id=rid,actor=actor,anchor=f['clock'],support_cost=cost,support_contrast=True)
        f['resource']-=cost;f['revision']+=1
        f['entry_receipts'][rid]=dict(fingerprint=fingerprint,run=deepcopy(run))
        return run
    before=digest(f)
    assert entry('BAD','X',1,True)=='INELIGIBLE' and digest(f)==before
    assert entry('BAD','A',0,True)=='STALE' and digest(f)==before
    assert entry('BAD','A',1,True,False)=='BLOCKED_SUPPORT' and digest(f)==before
    assert entry('BAD','A',1,True,True,False)=='BLOCKED_SUPPORT' and digest(f)==before
    low=deepcopy(f);f['resource']=1;before=digest(f)
    assert entry('BAD','A',1,True)=='INSUFFICIENT' and digest(f)==before
    f=low
    a=entry('NO-SUPPORT','A',1,False)
    b=entry('SUPPORTED','A',2,True)
    assert a['stock']==1 and b['stock']==3
    assert a['anchor']==b['anchor'] and a['actor']==b['actor']
    assert not a['known'] and not b['known'] and a['skill']==b['skill']==0
    assert f['resource']==10 and f['score']==1 and f['fame']==3
    before=digest(f);frozen=digest(b)
    assert digest(entry('SUPPORTED','A',2,True))==frozen and digest(f)==before
    assert entry('SUPPORTED','A',2,False)=='CONFLICT' and digest(f)==before
    # Same inquiry command/knowledge, only support changes available stock.
    # Set knowledge by the same committed action, not by injected reward.
    for r in (a,b):
        assert integrated_step(r,20)=='PENDING'
        assert integrated_step(r,20,dict(version=0,action='inquire'))=='OK'
    assert a['known'] and b['known']
    assert 'study' not in options(a) and 'study' in options(b)
    assert b['skill']==0 and b['trust']==0
    for r in (a,b):
        integrated_play(r,'study')
        assert r['ended'] and r['supported']==0
        assert all(e['before']+e['income']-e['cost']-e['used']==e['after']>=0 for e in r['events'])
    assert digest(f)==before
    assert digest(entry('SUPPORTED','A',2,True))==frozen
    assert grant('SUPPORTED',b,'A',True)==[0,0]
    assert f['resource']==10 and f['score']==1 and f['fame']==3
    print('PASS: local cross-run support changes study eligibility, not success; atomic rejection, frozen retry, no repeat grant or score consumption')
    print('TEST_ONLY: local support cost and receipt adapter; no concurrent database, historical eligibility, real entry service or economy balance proved')

if __name__=='__main__': verify_cross_run_support()

# Combined production/household slice in the existing integrated reducer.
# Abstract units and immediate synthetic operations only; no production economy or crop calendar.
def verify_production_care_exchange():
    def start(**changes):
        r=integrated(stock=3,need=1,contact=False,age=3,limit=8)
        r['phase_commitment']=dict(id='CARE',kind='care',status='OPEN',due=2,cost=1)
        r['production_test']=dict(raw=1,counter_food=4,counter_raw=0,land=True,
            facility=True,contact=True,willing=True,delivery=True)
        r['production_test'].update(changes)
        return r
    def advance(r, commands, stop=5):
        while r['t']<stop and not r['ended']:
            i=r['t']; result=integrated_step(r,20)
            if result=='PENDING':
                chosen=commands[i]
                assert chosen in r['pending']['options'],(i,chosen,r['pending'])
                assert integrated_step(r,20,dict(version=i,action=chosen))=='OK'
            else:
                assert result=='OK' and r['events'][-1]['action']==commands[i]
        return r
    care_first=['farm','process','fulfill','exchange','work']
    trade_first=['farm','process','exchange','work','work']
    full=advance(start(),care_first); other=advance(start(),trade_first)
    assert full['ended'] and other['ended']
    assert full['phase_commitment']['status']=='FULFILLED'
    assert other['phase_commitment']['status']=='BREACHED'
    assert full['phase_commitment']['resolvedAt']==other['phase_commitment']['resolvedAt']==2
    assert full['events'][2]['cost']==1 and other['events'][2]['cost']==0
    assert full['production_test']['counter_food']==other['production_test']['counter_food']==2
    assert full['production_test']['counter_raw']==other['production_test']['counter_raw']==1
    for commands in (care_first,trade_first):
        expected=advance(start(),commands)
        for boundary in range(1,5):
            partial=advance(start(),commands,boundary)
            assert digest(expected)==digest(advance(json.loads(digest(partial)),commands))
        for e in expected['events']:
            assert e['before']+e['income']-e['cost']-e['used']==e['after']>=0
            assert e['raw_before']+e['raw_in']-e['raw_out']-e['raw_transfer']==e['raw_after']>=0
            assert e['counter_food_before']-e['food_transfer']==e['counter_food_after']>=0
            assert e['counter_raw_before']+e['raw_transfer']==e['counter_raw_after']>=0
        assert len(expected['events'])==expected['t']==5
    for changes, forbidden in ((dict(land=False),'farm'),(dict(facility=False),'process'),
                               (dict(contact=False),'exchange'),(dict(counter_food=0),'exchange'),
                               (dict(raw=0),'farm')):
        r=start(**changes);assert forbidden not in options(r)
        assert integrated_step(r,20)=='PENDING'
        before=digest(r)
        assert integrated_step(r,20,dict(version=0,action=forbidden))=='ILLEGAL'
        assert digest(r)==before
    for changes in (dict(willing=False),dict(delivery=False)):
        r=start(**changes);assert 'exchange' in options(r)
        assert integrated_step(r,20)=='PENDING'
        assert integrated_step(r,20,dict(version=0,action='exchange'))=='OK'
        e=r['events'][-1]
        assert e['raw_transfer']==e['food_transfer']==0
        assert e['accepted']==changes.get('willing',True)
        assert r['production_test']['raw']==1 and r['production_test']['counter_food']==4
        assert r['t']==1
        before=digest(r)
        assert integrated_step(r,20,dict(version=0,action='exchange')) in ('PENDING','ILLEGAL')
        # A stale command may first encounter a newly pending decision, but cannot transfer.
        assert r['production_test']['raw']==1 and r['production_test']['counter_food']==4 and r['t']==1
    print('PASS: existing reducer production, bilateral delivery and care deadline; 8 recovery contrasts; isolated abstract units only')

if __name__=='__main__': verify_production_care_exchange()

# Local knowledge use and directional credit contrast in the same integrated reducer.
# The recipient's deterministic policy is a test substitute, not a social simulator.
def verify_knowledge_social_continuity():
    def start(**changes):
        r=integrated(stock=12,need=1,contact=True,age=3,limit=10)
        r['phase_commitment']=dict(id='CARE',kind='care',status='OPEN',due=3,cost=1)
        r['social_test']=dict(teacher_willing=True,instruction=True,knowledgeRef=None,
            material=True,materialRef='DOC-TEST',understood=None,source_reachable=True,
            source_willing=True,learner_reachable=True,learner_willing=True,
            teaching_delivery=True,taught=False,learnerKnowledge=None,
            recipient_reachable=True,recipient_willing=True,recipient_capacity=1,
            message_delivery=True,heard={},asked=False,response=None)
        r['social_test'].update(changes)
        return r
    def advance(r,commands,stop=None):
        stop=len(commands) if stop is None else stop
        while r['t']<stop:
            i=r['t'];assert integrated_step(r,20)=='PENDING'
            assert commands[i] in r['pending']['options'],(i,r['pending'])
            assert integrated_step(r,20,dict(version=i,action=commands[i]))=='OK'
        return r
    path=['inquire','study','interpret','fulfill','teach','inform','social_request']
    f=family();baseline=digest(f)
    full=advance(start(),path);s=full['social_test']
    assert full['ended'] and full['skill']==1
    assert s['knowledgeRef']=='E1' and s['understood']==dict(mode='self',source='E1')
    assert s['learnerKnowledge']==dict(source='E1',event='E4')
    assert full['phase_commitment']['status']=='FULFILLED'
    assert s['heard']=={'CARE':dict(source='CARE',event='E5')}
    assert s['response']=='ACCEPTED' and s['recipient_capacity']==1
    # Consent without actual instruction cannot enable interpretation or teaching.
    for changes in (dict(instruction=False),dict(teacher_willing=False)):
        r=advance(start(**changes),path,2)
        assert r['skill']==0 and r['social_test']['knowledgeRef'] is None
        assert 'interpret' not in options(r) and 'teach' not in options(r)
        assert 'consult' in options(r)
        before=digest(r)
        assert integrated_step(r,20,dict(version=2,action='interpret'))=='ILLEGAL'
        assert digest(r)==before
        r=advance(r,['inquire','study','consult'],3)
        assert r['social_test']['understood']==dict(mode='consult',source='DOC-TEST')
        assert r['social_test']['knowledgeRef'] is None
    for changes in (dict(learner_willing=False),dict(teaching_delivery=False)):
        r=advance(start(**changes),path)
        assert r['social_test']['learnerKnowledge'] is None and not r['social_test']['taught']
    for changes in (dict(recipient_capacity=0),dict(recipient_willing=False),dict(message_delivery=False)):
        r=advance(start(**changes),path)
        assert r['social_test']['response']=='REFUSED'
        assert bool(r['social_test']['heard'])==changes.get('message_delivery',True)
    unknown=advance(start(),['inquire','study','interpret','fulfill','teach','work','social_request'])
    assert unknown['social_test']['heard']=={} and unknown['social_test']['response']=='REFUSED'
    assert unknown['phase_commitment']['status']=='FULFILLED'
    not_done=advance(start(),['inquire','study','interpret','work'],4)
    assert not_done['phase_commitment']['status']=='BREACHED' and 'inform' not in options(not_done)
    cut=advance(start(),path,6)
    assert 'inform' not in options(cut)
    before=digest(cut);assert integrated_step(cut,20,dict(version=5,action='inform'))=='ILLEGAL' and digest(cut)==before
    for commands in (path,['inquire','study','interpret','fulfill','teach','work','social_request']):
        expected=advance(start(),commands)
        for boundary in range(1,7):
            partial=advance(start(),commands,boundary)
            assert digest(expected)==digest(advance(json.loads(digest(partial)),commands))
        assert all(e['before']+e['income']-e['cost']-e['used']==e['after']>=0 for e in expected['events'])
    assert digest(f)==baseline
    fresh=start();assert fresh['social_test']['knowledgeRef'] is None and fresh['social_test']['heard']=={}
    print('PASS: existing reducer actual knowledge, application, teaching, fulfilled-credit delivery, independent refusal and 12 recovery contrasts; TEST_ONLY')

if __name__=='__main__': verify_knowledge_social_continuity()

# Locality contrast on the same integrated reducer. Both places are synthetic;
# the atomic arrival and portable inventory are explicit test assumptions.
def verify_migration_continuity():
    def start(**changes):
        r=integrated(stock=18,need=1,contact=True,age=3,limit=10)
        r['phase_commitment']=dict(id='CARE',kind='care',status='OPEN',due=5,cost=1,location='A')
        r['production_test']=dict(raw=2,counter_food=4,counter_raw=0,land=True,
            facility=True,contact=True,willing=True,delivery=True)
        r['social_test']=dict(teacher_willing=True,instruction=True,knowledgeRef=None,
            material=True,materialRef='DOC-TEST',understood=None,source_reachable=True,
            source_willing=True,learner_reachable=True,learner_willing=True,
            teaching_delivery=True,taught=False,learnerKnowledge=None,
            recipient_reachable=True,recipient_willing=True,recipient_capacity=1,
            message_delivery=True,heard={},asked=False,response=None)
        r['migration_test']=dict(location='A',authorized=True,reachable=True,cost=2,arrivals=0,
            places={'A':dict(name='old',template='SHARED',work=True,land=True,facility=True,teacher=True,old_contacts=True),
                    'B':dict(name='new',template='SHARED',work=True,land=False,facility=False,teacher=False,old_contacts=False)})
        r['migration_test'].update(changes)
        return r
    def advance(r,commands,stop=None):
        stop=len(commands) if stop is None else stop
        while r['t']<stop:
            i=r['t'];result=integrated_step(r,20)
            if result=='PENDING':
                assert commands[i] in r['pending']['options'],(i,r['pending'])
                assert integrated_step(r,20,dict(version=i,action=commands[i]))=='OK'
            else:
                assert result=='OK' and r['events'][-1]['action']==commands[i]
        return r
    path=['inquire','study','relocate','interpret','work','work','work']
    stay=['inquire','study','farm','interpret','fulfill','inform','social_request']
    f=family();base=digest(f)
    cut=advance(start(),path,2)
    assert {'farm','process','exchange','study','fulfill','teach','relocate'}<=set(options(cut))
    arrived=advance(json.loads(digest(cut)),path,3)
    assert arrived['migration_test']['location']=='B' and arrived['migration_test']['arrivals']==1
    assert arrived['skill']==cut['skill']==1
    assert arrived['social_test']['knowledgeRef']==cut['social_test']['knowledgeRef']=='E1'
    assert arrived['phase_commitment']==cut['phase_commitment']
    assert arrived['production_test']==cut['production_test']
    assert arrived['stock']==cut['stock']-3 # travel cost and normal consumption
    assert not {'farm','process','exchange','study','request','fulfill','teach','inform','social_request','relocate'}&set(options(arrived))
    assert {'interpret','work'}<=set(options(arrived))
    before=digest(arrived)
    assert integrated_step(arrived,20,dict(version=2,action='relocate'))=='ILLEGAL' and digest(arrived)==before
    full=advance(start(),path);local=advance(start(),stay)
    assert full['ended'] and local['ended']
    assert full['phase_commitment']['status']=='BREACHED' and full['phase_commitment']['resolvedAt']==5
    assert local['phase_commitment']['status']=='FULFILLED'
    assert full['social_test']['understood']==dict(mode='self',source='E1')
    assert local['social_test']['response']=='ACCEPTED'
    assert full['social_test']['heard']=={} and full['social_test']['response'] is None
    assert full['production_test']['counter_food']==4 and full['production_test']['raw']==2
    for changes in (dict(authorized=False),dict(reachable=False),dict(cost=100)):
        r=start(**changes);assert 'relocate' not in options(r)
        assert integrated_step(r,20)=='PENDING'
        before=digest(r)
        assert integrated_step(r,20,dict(version=0,action='relocate'))=='ILLEGAL' and digest(r)==before
    no_work=json.loads(digest(arrived))
    no_work['migration_test']['places']['B']['work']=False
    assert 'work' not in options(no_work) and 'rest' in options(no_work)
    assert advance(no_work,['inquire','study','relocate','interpret','rest','rest','rest'])['events'][4]['income']==0
    renamed=json.loads(digest(arrived))
    renamed['migration_test']['places']['B']['name']='different display name'
    assert options(renamed)==options(arrived)
    for commands in (path,stay):
        expected=advance(start(),commands)
        for boundary in range(1,7):
            partial=advance(start(),commands,boundary)
            assert digest(expected)==digest(advance(json.loads(digest(partial)),commands))
        assert all(e['before']+e['income']-e['cost']-e['used']==e['after']>=0 for e in expected['events'])
        assert sum(e['locationBefore']!=e['locationAfter'] for e in expected['events'])==expected['migration_test']['arrivals']
    assert digest(f)==base
    print('PASS: synthetic authorized arrival, locality gates, retained knowledge and obligations, 12 recovery contrasts; no historical travel or population policy')

if __name__=='__main__': verify_migration_continuity()

# Office lifecycle eligibility contrast, not a historical appointment generator.
# Externally authorized synthetic notice and appointment facts are explicitly
# injected by the fixture between committed steps. They are not earned by a title,
# recommendation, response or skill score, and they grant no income or reward.
def verify_office_continuity():
    def start(**changes):
        r=integrated(stock=12,need=1,contact=False,age=3,limit=10)
        r['phase_commitment']=dict(id='CARE',kind='care',status='OPEN',due=4,cost=1)
        r['office_test']=dict(scope=True,jurisdiction='A',authorized_recommender=True,
            eligible=True,opportunity_open=True,recommender_willing=True,
            recommendation=None,notice=None,response=None,appointment=None,
            decline_allowed=True,duty_open=True,duty_done=None,title='display only')
        r['office_test'].update(changes)
        return r
    def act(r,action):
        i=r['t'];result=integrated_step(r,20)
        if result=='PENDING':
            assert action in r['pending']['options'],(i,r['pending'])
            assert integrated_step(r,20,dict(version=i,action=action))=='OK'
        else:
            assert result=='OK' and r['events'][-1]['action']==action
    def advance(r,commands,stop=None,notice=True,appointment=True):
        stop=len(commands) if stop is None else stop
        while r['t']<stop:
            i=r['t'];o=r['office_test']
            # These are fixed exogenous test inputs, not inferred appointments.
            if i==1 and notice: o['notice']=dict(id='NOTICE',source='AUTHORIZED-TEST')
            if i==3 and appointment: o['appointment']=dict(id='OFFICE',source='AUTHORIZED-TEST',expires=5)
            act(r,commands[i])
        return r
    path=['seek_recommendation','respond_notice','work','perform_duty','fulfill','work','work']
    no_office=['seek_recommendation','respond_notice','work','work','fulfill','work','work']
    f=family();base=digest(f)
    recommended=advance(start(),path,1)
    assert recommended['office_test']['recommendation']['accepted']
    assert not {'respond_notice','perform_duty'}&set(options(recommended))
    responded=advance(start(),path,2)
    assert responded['office_test']['response']['accepted']
    assert responded['office_test']['appointment'] is None and 'perform_duty' not in options(responded)
    full=advance(start(),path);ordinary=advance(start(),no_office,appointment=False)
    assert full['ended'] and ordinary['ended']
    assert full['office_test']['duty_done']==dict(event='E3',appointment='OFFICE')
    assert ordinary['office_test']['duty_done'] is None
    assert full['events'][3]['income']==full['events'][3]['cost']==0
    assert full['phase_commitment']['status']==ordinary['phase_commitment']['status']=='FULFILLED'
    expired=advance(start(),['seek_recommendation','respond_notice','work','work','fulfill'],5)
    assert expired['office_test']['appointment'] is not None
    assert expired['office_test']['duty_done'] is None and 'perform_duty' not in options(expired)
    for changes in (dict(scope=None),dict(scope=False),dict(authorized_recommender=False),
                    dict(eligible=False),dict(opportunity_open=False)):
        r=start(**changes);assert 'seek_recommendation' not in options(r)
        before=digest(r);assert integrated_step(r,20,dict(version=0,action='seek_recommendation'))=='ILLEGAL'
        assert digest(r)==before
    refused=start(recommender_willing=False);act(refused,'seek_recommendation')
    assert refused['office_test']['recommendation']['accepted'] is False
    assert 'perform_duty' not in options(refused)
    no_notice=advance(start(),['seek_recommendation','work'],2,notice=False,appointment=False)
    assert no_notice['office_test']['response'] is None and 'respond_notice' not in options(no_notice)
    declined=advance(start(),['seek_recommendation','decline_notice','work'],3,appointment=False)
    assert declined['office_test']['response']['accepted'] is False
    assert 'perform_duty' not in options(declined)
    restricted=start(decline_allowed=False);restricted['office_test']['notice']=dict(id='NOTICE',source='AUTHORIZED-TEST')
    assert 'respond_notice' in options(restricted) and 'decline_notice' not in options(restricted)
    renamed=start(title='high title');assert options(renamed)==options(start())
    for change in (dict(scope=None),dict(scope=False),dict(duty_open=False)):
        r=advance(start(),path,3);r['office_test'].update(change)
        r['office_test']['appointment']=dict(id='OFFICE',source='AUTHORIZED-TEST',expires=5)
        assert 'perform_duty' not in options(r)
    for commands,appointment in ((path,True),(no_office,False)):
        expected=advance(start(),commands,appointment=appointment)
        for boundary in range(1,7):
            partial=advance(start(),commands,boundary,appointment=appointment)
            assert digest(expected)==digest(advance(json.loads(digest(partial)),commands,appointment=appointment))
        assert all(e['before']+e['income']-e['cost']-e['used']==e['after']>=0 for e in expected['events'])
    assert digest(f)==base
    print('PASS: synthetic recommendation, notice, response, explicit appointment, duty, expiry and 12 recovery contrasts; no historical appointment process')

if __name__=='__main__': verify_office_continuity()

# One continuous Run with all existing local test options enabled. The entry
# adapter and settlement receipt are synthetic, not production transactions.
def verify_whole_life_composition():
    def start(f,rid,actor):
        entry=enter(f,rid,actor,0)
        r=integrated(stock=20,need=1,contact=True,age=3,limit=19)
        r.update(id=entry['id'],actor=entry['actor'],anchor=entry['start'],
                 frozenPerson=deepcopy(f['people'][actor]))
        r['phase_commitment']=dict(id='CARE',kind='care',status='OPEN',due=6,cost=1,location='A')
        r['production_test']=dict(raw=2,counter_food=4,counter_raw=0,land=True,
            facility=True,contact=True,willing=True,delivery=True)
        r['social_test']=dict(teacher_willing=True,instruction=True,knowledgeRef=None,
            material=True,materialRef='DOC-TEST',understood=None,source_reachable=True,
            source_willing=True,learner_reachable=True,learner_willing=True,
            teaching_delivery=True,taught=False,learnerKnowledge=None,
            recipient_reachable=True,recipient_willing=True,recipient_capacity=1,
            message_delivery=True,heard={},asked=False,response=None)
        r['migration_test']=dict(location='A',authorized=True,reachable=True,cost=2,arrivals=0,
            places={'A':dict(name='old',template='SHARED',work=True,land=True,facility=True,teacher=True,old_contacts=True),
                    'B':dict(name='new',template='SHARED',work=True,land=False,facility=False,teacher=False,old_contacts=False)})
        r['office_test']=dict(scope=True,jurisdiction='B',authorized_recommender=True,
            eligible=True,opportunity_open=True,recommender_willing=True,
            recommendation=None,notice=None,response=None,appointment=None,
            decline_allowed=True,duty_open=True,duty_done=None,title='display only')
        return r
    # Choices are explicit test commands, not a claim of emergent narrative.
    path=['farm','process','exchange','inquire','study','interpret','fulfill','teach',
          'inform','social_request','relocate','seek_recommendation','respond_notice','perform_duty','work','work']
    ordinary=['farm','process','exchange','inquire','study','interpret','fulfill','teach',
              'inform','social_request','work','work','work','work','work','work']
    def advance(r,commands,stop=16,appointed=True):
        while r['t']<stop:
            i=r['t'];o=r['office_test']
            # Explicit external facts only in the nominated synthetic test path.
            if appointed and i==12: o['notice']=dict(id='NOTICE',source='AUTHORIZED-TEST')
            if appointed and i==13: o['appointment']=dict(id='OFFICE',source='AUTHORIZED-TEST',expires=14)
            result=integrated_step(r,20)
            if result=='PENDING':
                assert commands[i] in r['pending']['options'],(i,r['pending'])
                assert integrated_step(r,20,dict(version=i,action=commands[i]))=='OK'
            else:
                assert result=='OK' and r['events'][-1]['action']==commands[i]
        return r
    f=family();base=digest(f)
    full=advance(start(f,'WHOLE','A'),path)
    local=advance(start(f,'LOCAL','A'),ordinary,appointed=False)
    assert digest(f)==base
    assert full['ended'] and local['ended'] and full['t']==local['t']==16
    assert full['terminal_evidence']['eventCount']==16
    assert full['phase_commitment']['status']==local['phase_commitment']['status']=='FULFILLED'
    assert full['social_test']['knowledgeRef']==local['social_test']['knowledgeRef']=='E4'
    assert full['social_test']['learnerKnowledge']['source']=='E4'
    assert full['social_test']['heard']==local['social_test']['heard']
    assert full['social_test']['response']==local['social_test']['response']=='ACCEPTED'
    assert full['migration_test']['location']=='B' and local['migration_test']['location']=='A'
    assert full['office_test']['duty_done']==dict(event='E13',appointment='OFFICE')
    assert local['office_test']['duty_done'] is None
    assert full['events'][13]['income']==0
    assert full['production_test']['counter_raw']==local['production_test']['counter_raw']==1
    assert full['production_test']['counter_food']==local['production_test']['counter_food']==2
    for commands,appointed,rid in ((path,True,'WHOLE'),(ordinary,False,'LOCAL')):
        expected=advance(start(f,rid,'A'),commands,appointed=appointed)
        for boundary in range(1,16):
            partial=advance(start(f,rid,'A'),commands,boundary,appointed=appointed)
            assert digest(expected)==digest(advance(json.loads(digest(partial)),commands,appointed=appointed))
        assert all(e['before']+e['income']-e['cost']-e['used']==e['after']>=0 for e in expected['events'])
        assert all(e['raw_before']+e['raw_in']-e['raw_out']-e['raw_transfer']==e['raw_after']>=0 for e in expected['events'])
    # Independent canonical progress while an old Run is still in flight.
    active=advance(start(f,'WHOLE','A'),path,10)
    before=digest(active)
    assert sync(f,8,8)=='OK' and digest(active)==before
    assert active['anchor']==0 and f['clock']==8
    assert f['people']['A']['end']==5 and 'C' in f['people']
    assert digest(full)==digest(advance(active,path))
    # Explicitly adapt an actual completed care fact to the legacy synthetic
    # cooperation receipt policy. This is not approval of a reward category.
    # No reward derives from local inventory, office title or migration.
    evidence=next(e for e in full['events'] if e['action']=='fulfill' and e['commitmentStatus']=='FULFILLED')
    receipt=dict(id=full['id'],actor=full['actor'],ended=full['ended'],done=bool(evidence))
    family_before=digest(f)
    assert settle(f,receipt,False)=='BLOCKED_DECISION' and digest(f)==family_before
    assert settle(f,dict(receipt,ended=False),True)=='BLOCKED_DECISION' and digest(f)==family_before
    people_before=digest(f['people']);events_before=digest(f['events'])
    assert settle(f,receipt,True)==[3,1]
    confirmed=digest(f)
    assert settle(f,receipt,True)==[3,1] and digest(f)==confirmed
    assert settle(f,dict(receipt,id='REPEAT'),True)==[0,0]
    assert f['clock']==8 and digest(f['people'])==people_before and digest(f['events'])==events_before
    assert f['resource']==13 and f['fame']==3
    next_run=start(f,'NEXT','C')
    assert next_run['anchor']==8 and next_run['actor']=='C' and next_run['t']==0
    assert next_run['skill']==0 and next_run['social_test']['heard']=={}
    assert next_run['office_test']['appointment'] is None and next_run['migration_test']['location']=='A'
    terminal=digest(full)
    assert integrated_step(full,20)=='ENDED' and digest(full)==terminal
    print('PASS: two composed 16-step synthetic lives, 30 recovery contrasts, independent family progression and receipt/next-entry adapters; not real gameplay or a production economy')

if __name__=='__main__': verify_whole_life_composition()
