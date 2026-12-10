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
    a=['work']
    if r['contact'] and not r['known']: a.append('inquire')
    if r['known'] and r['stock']>=2: a.append('study')
    if r['skill']>=2 and r['known']: a.append('request')
    return a

def integrated_step(r, coverage, decision=None):
    if r['ended']: return 'ENDED'
    if r['t']>=coverage: return 'BLOCKED_HISTORY'
    a=options(r)
    # Opportunity cost arises from competing legal actions, not a fixed date.
    conflict='study' in a and r['stock']<r['need']+3
    if r['pending'] is None and conflict:
        r['pending']={'version':r['t'],'options':a}; return 'PENDING'
    if r['pending'] is not None:
        if decision is None: return 'PENDING'
        if decision.get('version')!=r['t'] or decision.get('action') not in a: return 'ILLEGAL'
        action=decision['action'];r['pending']=None
    elif decision is not None: return 'ILLEGAL'
    else:
        weights={'work': 5 if r['stock']<r['need']+2 else 0,
                 'inquire':4,'study':3 if r['trait']=='careful' else 2,
                 'request':5 if r['supported']==0 else -1}
        action=max(a,key=lambda k:(weights[k],-a.index(k)))
    before=r['stock'];income=cost=0;accepted=None
    if action=='work': income=3
    elif action=='inquire': r['known']=True
    elif action=='study': cost=2;r['skill']+=1
    elif action=='request':
        accepted=r['capacity']>0
        if accepted: r['capacity']-=1;r['supported']+=1;r['trust']+=1
        else: r['trust']-=1
    available=before+income-cost;used=min(available,r['need']);r['stock']=available-used;r['unmet']+=r['need']-used
    r['events'].append(dict(t=r['t'],action=action,before=before,income=income,cost=cost,used=used,after=r['stock'],accepted=accepted))
    r['t']+=1;r['age']+=1
    if r['age']>=r['limit']: r['ended']=True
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
    # Synthetic intervals and identifiers, never actual Han/Wei chronology.
    # Scope is independently resolved per rule at the current local time.
    default_scopes={
        'HS-03':dict(start=0,end=8,places=('A',),roles=('adult',)),
        'HS-06':dict(start=0,end=8,places=('A','B'),roles=('adult','worker')),
    }
    def simulate(policy, *, contact=True, willing=True, scope=True, capacity=2, work=True, coverage=12, saved=None, deliver=True, scopes=None, place='A', role='adult', later_offer=False, later_known=True, later_capacity=True, later_willing=True, starting_stock=0, household_need=3, preference='learn'):
        active_scopes=default_scopes if scopes is None else scopes
        r=deepcopy(saved) if saved is not None else dict(t=0,stock=starting_stock,need=household_need,preference=preference,known=False,asked=False,response=None,aid=0,npc_stock=capacity,skill=0,unmet=0,events=[],prompts=[],ended=False)
        while r['t']<coverage and not r['ended']:
            t=r['t']; before=r['stock']; npc_before=r['npc_stock']; income=cost=transfer=0
            def legal(sid,conditions,stage='implementation'):
                window=active_scopes.get(sid)
                matches=bool(scope and window and window['start']<=t<window['end'] and place in window['places'] and role in window['roles'])
                return evaluate(samples[sid],conditions,test_mode=True,scope_match=matches,stage=stage)=='TEST_OPPORTUNITY_ONLY'
            # Discover a pre-existing contact; discovery never creates the contact or its resources.
            actions=['rest']
            if legal('HS-06',dict(work_opportunity=work,work_capacity=True,time_available=True)): actions.append('work')
            if contact and not r['known']: actions.append('inquire')
            if r['known'] and not r['asked'] and legal('HS-03',dict(intermediary_reachable=contact,time_available=True),stage='request'): actions.append('request')
            if r['response']=='accepted' and r['aid']==0 and r['skill']==0 and deliver and r['npc_stock']>=2 and legal('HS-03',dict(intermediary_reachable=contact,intermediary_accepts=True,time_available=True)): actions.append('receive')
            if r['known'] and legal('HS-03',dict(intermediary_reachable=contact,intermediary_accepts=r['response']=='accepted',time_available=True)) and r['aid']>0: actions.append('study')
            # A synthetic later opportunity, independent of HS historical admission.
            # Its qualification derives from a committed study fact, not a display label.
            prior={e['action']:e for e in r['events']}
            later_open=later_offer and later_known and later_capacity and contact and not r['ended']
            if later_open and 'study' in prior and 'assist_request' not in prior:
                actions.append('assist_request')
            if later_open and prior.get('assist_request',{}).get('response')=='accepted' and 'assist_perform' not in prior:
                actions.append('assist_perform')
            # A material new opportunity is surfaced once; repeated ordinary labor is not a prompt.
            goal=None; goal_reason=None
            if policy=='autonomous':
                # TEST_ONLY ordering, not a formal personality model. Only rank
                # already-legal actions; scarcity may prevent all development.
                if 'work' in actions and before<r['need']:
                    action,goal,goal_reason='work','livelihood','known_household_shortfall'
                elif 'assist_perform' in actions:
                    action,goal,goal_reason='assist_perform','honor_commitment','accepted_and_currently_feasible'
                elif r['preference']=='learn' and any(k in actions for k in ('study','receive','request','inquire','assist_request')):
                    action=next(k for k in ('study','receive','request','inquire','assist_request') if k in actions)
                    goal='cooperation' if action=='assist_request' else 'learning'
                    goal_reason='known_opportunity_and_preference'
                elif 'work' in actions:
                    action,goal,goal_reason='work','livelihood','development_unavailable_or_not_preferred'
                else:
                    action,goal,goal_reason='rest','conserve','no_selected_feasible_development_or_work'
            elif 'inquire' in actions and 'work' in actions and not any(x['id']=='contact' for x in r['prompts']):
                r['prompts'].append(dict(id='contact',t=t,options=['work','inquire']))
                action='inquire' if policy=='explore' else 'work'
            elif 'request' in actions: action='request'
            elif 'receive' in actions: action='receive'
            elif 'study' in actions: action='study'
            elif 'assist_request' in actions: action='assist_request'
            elif 'assist_perform' in actions: action='assist_perform'
            elif 'work' in actions: action='work'
            else: action='rest'
            response=None
            parents={'request':['inquire'],'receive':['request'],'study':['receive'],
                     'assist_request':['study'],'assist_perform':['assist_request','study']}
            refs=[prior[k]['eventId'] for k in parents.get(action,[])]
            if action=='work': income=3
            elif action=='inquire': r['known']=True
            elif action=='request':
                r['asked']=True
                # Acceptance records a response, not a transfer or learning result.
                r['response']='accepted' if willing and r['npc_stock']>=2 else 'refused'
                response=r['response']
            elif action=='assist_request':
                response='accepted' if later_willing else 'refused'
            # Actual assistance consumes one local time step, with no automatic grant.
            elif action=='assist_perform': pass
            elif action=='receive':
                transfer=2;r['npc_stock']-=transfer;r['aid']+=1
            elif action=='study': r['aid']-=1;r['skill']+=1
            available=before+income+transfer-cost;used=min(available,r['need'])
            r['stock']=available-used;r['unmet']+=r['need']-used
            r['events'].append(dict(eventId=len(r['events'])+1,causalRefs=refs,legalActions=actions,response=response,goal=goal,goalReason=goal_reason,t=t,action=action,before=before,income=income,transfer=transfer,cost=cost,used=used,after=r['stock'],npc_before=npc_before,npc_after=r['npc_stock']))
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
    # Mixed applicability: a blocked study rule must not disable unrelated work.
    only_work=simulate('explore',place='B')
    assert only_work['skill']==0 and not any(e['action']=='request' for e in only_work['events'])
    assert any(e['action']=='work' for e in only_work['events'])
    worker=simulate('explore',role='worker')
    assert worker['skill']==0 and any(e['income'] for e in worker['events'])
    no_work=simulate('explore',scopes={'HS-03':default_scopes['HS-03']})
    assert not any(e['income'] for e in no_work['events'])
    # Window expires after a request is accepted, before actual delivery.
    expiring={**default_scopes,'HS-03':{**default_scopes['HS-03'],'end':2}}
    before_boundary=simulate('explore',scopes=expiring,coverage=2)
    assert before_boundary['response']=='accepted' and before_boundary['skill']==0
    after_boundary=simulate('explore',scopes=expiring,saved=json.loads(digest(before_boundary)))
    assert after_boundary['response']=='accepted' and after_boundary['skill']==0
    assert not any(e['transfer'] for e in after_boundary['events'])
    assert any(e['income'] for e in after_boundary['events'] if e['t']>=2)
    assert after_boundary['events'][:len(before_boundary['events'])]==before_boundary['events']
    assert digest(after_boundary)==digest(simulate('explore',scopes=expiring))
    # Same later opportunity at the same local time: actual study, acceptance
    # without delivery, and refusal must produce different legal action sets.
    learned=simulate('explore',coverage=4)
    promised=simulate('explore',coverage=4,deliver=False)
    refused=simulate('explore',coverage=4,willing=False)
    assert learned['skill']==1 and promised['response']=='accepted' and refused['response']=='refused'
    assert promised['skill']==refused['skill']==0
    for start,can_request in [(learned,True),(promised,False),(refused,False)]:
        end=simulate('explore',saved=json.loads(digest(start)),later_offer=True,deliver=False)
        tail=end['events'][len(start['events']):]
        assert ('assist_request' in tail[0]['legalActions'])==can_request
        assert any(e['action']=='assist_perform' for e in tail)==can_request
        assert end['events'][:len(start['events'])]==start['events']
        assert all(e['before']+e['income']+e['transfer']-e['cost']-e['used']==e['after']>=0 for e in tail)
    offered=simulate('explore',saved=learned,later_offer=True,coverage=5)
    offer_event=offered['events'][-1]
    assert offer_event['action']=='assist_request' and offer_event['response']=='accepted'
    study=next(e for e in learned['events'] if e['action']=='study')
    assert offer_event['causalRefs']==[study['eventId']]
    assert not any(e['action']=='assist_perform' for e in offered['events'])
    decline=simulate('explore',saved=learned,later_offer=True,later_willing=False)
    assert any(e['action']=='assist_request' and e['response']=='refused' for e in decline['events'])
    assert not any(e['action']=='assist_perform' for e in decline['events'])
    for unavailable in [dict(later_known=False),dict(later_capacity=False),dict(contact=False)]:
        paused=simulate('explore',saved=learned,later_offer=True,**unavailable)
        assert not any(e['action']=='assist_request' for e in paused['events'])
        assert paused['skill']==1 and study in paused['events']
    lost=simulate('explore',saved=offered,later_offer=True,later_capacity=False,coverage=6)
    assert 'assist_perform' not in lost['events'][-1]['legalActions'] and study in lost['events']
    recovered=simulate('explore',saved=json.loads(digest(lost)),later_offer=True)
    done=next(e for e in recovered['events'] if e['action']=='assist_perform')
    assert done['causalRefs']==[offer_event['eventId'],study['eventId']]
    assert recovered['skill']==1 and sum(e['action']=='assist_perform' for e in recovered['events'])==1
    assert all(all(ref<e['eventId'] for ref in e['causalRefs']) for e in recovered['events'])
    continuous=simulate('explore',saved=learned,later_offer=True)
    assert digest(continuous)==digest(simulate('explore',saved=json.loads(digest(offered)),later_offer=True))
    assert digest(learned)==digest(simulate('explore',coverage=4))
    print('PASS: committed learning vs unfulfilled/refused, later eligibility, independent response, actual cooperation, temporary loss/recovery and causal replay; TEST_ONLY')
    # Same legal opportunities, different resources or persistent preferences.
    rich=simulate('autonomous',starting_stock=12,household_need=1,later_offer=True)
    provider=simulate('autonomous',starting_stock=12,household_need=1,later_offer=True,preference='provide')
    scarce=simulate('autonomous',starting_stock=0,household_need=1,later_offer=True)
    assert rich['events'][0]['legalActions']==provider['events'][0]['legalActions']==scarce['events'][0]['legalActions']
    assert rich['events'][0]['action']=='inquire' and provider['events'][0]['action']=='work'
    assert scarce['events'][0]['goalReason']=='known_household_shortfall'
    assert scarce['events'][1]['goal']=='learning' and scarce['skill']==1
    assert any(e['action']=='assist_perform' and e['goal']=='honor_commitment' for e in rich['events'])
    assert provider['skill']==0 and all(e['goal']=='livelihood' for e in provider['events'])
    poor=simulate('autonomous',starting_stock=0,household_need=3,later_offer=True)
    assert poor['skill']==0 and all(e['action']=='work' for e in poor['events'])
    rejection=simulate('autonomous',starting_stock=12,household_need=1,willing=False,later_offer=True)
    assert rejection['response']=='refused' and rejection['skill']==0
    assert rejection['events'][2]['goal']=='livelihood' and sum(e['action']=='request' for e in rejection['events'])==1
    # A known accepted obligation can be temporarily unperformable. The
    # commitment remains in the causal record; no breach policy is invented.
    pledged=simulate('autonomous',starting_stock=12,household_need=1,later_offer=True,coverage=5)
    assert pledged['events'][-1]['action']=='assist_request' and pledged['events'][-1]['response']=='accepted'
    interrupted=simulate('autonomous',saved=pledged,later_offer=True,later_capacity=False,coverage=6)
    assert interrupted['events'][-1]['goal']=='livelihood' and not any(e['action']=='assist_perform' for e in interrupted['events'])
    recovered_goal=simulate('autonomous',saved=json.loads(digest(interrupted)),later_offer=True)
    assert recovered_goal['events'][6]['goal']=='honor_commitment'
    for r in (rich,provider,scarce,poor,rejection,recovered_goal):
        assert all(e['action'] in e['legalActions'] and e['goalReason'] for e in r['events'])
        assert all(e['before']+e['income']+e['transfer']-e['cost']-e['used']==e['after']>=0 for e in r['events'])
    partial=simulate('autonomous',starting_stock=0,household_need=1,later_offer=True,coverage=3)
    assert digest(scarce)==digest(simulate('autonomous',saved=json.loads(digest(partial)),later_offer=True))
    assert digest(rich)==digest(simulate('autonomous',saved=json.loads(digest(pledged)),later_offer=True))
    print('PASS: synthetic autonomous goal ranking, household pressure, preference contrast, refusal fallback, obligation recovery and deterministic resume; NOT_RUNTIME_APPROVAL')
    print('PASS: independent synthetic scope windows, place/role contrasts, expiry after acceptance, boundary replay; NOT_RUNTIME_APPROVAL')
    print('PASS: 12 opportunity trajectories plus accepted/unfulfilled, lost contact and restored delivery contrasts; TEST_ONLY')
    print('TEST_ONLY recovery contrast:',[(x['skill'],x['unmet'],len(x['prompts'])) for x in (a,b)])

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
