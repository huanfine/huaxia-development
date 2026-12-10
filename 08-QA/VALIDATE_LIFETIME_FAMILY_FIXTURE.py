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
    def simulate(policy, *, contact=True, willing=True, scope=True, capacity=2, work=True, coverage=12, saved=None, deliver=True, scopes=None, place='A', role='adult', later_offer=False, later_known=True, later_capacity=True, later_willing=True, starting_stock=0, household_need=3, preference='learn', identity=None, assist_due=8, employer_stock=100):
        active_scopes=default_scopes if scopes is None else scopes
        r=deepcopy(saved) if saved is not None else dict(t=0,stock=starting_stock,need=household_need,preference=preference,known=False,asked=False,response=None,aid=0,npc_stock=capacity,skill=0,unmet=0,events=[],prompts=[],ended=False,
                    identity=deepcopy(identity),limit=identity['limit'] if identity else 8,assist_due=assist_due,terminal=None,employer_stock=employer_stock)
        while r['t']<coverage and not r['ended']:
            t=r['t']; before=r['stock']; npc_before=r['npc_stock']; employer_before=r['employer_stock']; income=cost=transfer=0
            def legal(sid,conditions,stage='implementation'):
                window=active_scopes.get(sid)
                # Missing research scope is not evidence of historical inapplicability.
                matches=None if not scope or window is None else (window['start']<=t<window['end'] and place in window['places'] and role in window['roles'])
                return evaluate(samples[sid],conditions,test_mode=True,scope_match=matches,stage=stage)=='TEST_OPPORTUNITY_ONLY'
            # Discover a pre-existing contact; discovery never creates the contact or its resources.
            actions=['rest']
            # This fixture models only immediately paid work, not all labor or credit contracts.
            # Payment capacity is objective and synthetic; no general historical wage rule.
            if employer_before>=3 and legal('HS-06',dict(work_opportunity=work,work_capacity=True,time_available=True)): actions.append('work')
            if contact and not r['known']: actions.append('inquire')
            if r['known'] and not r['asked'] and legal('HS-03',dict(intermediary_reachable=contact,time_available=True),stage='request'): actions.append('request')
            if r['response']=='accepted' and r['aid']==0 and r['skill']==0 and deliver and r['npc_stock']>=2 and legal('HS-03',dict(intermediary_reachable=contact,intermediary_accepts=True,time_available=True)): actions.append('receive')
            if r['known'] and legal('HS-03',dict(intermediary_reachable=contact,intermediary_accepts=r['response']=='accepted',time_available=True)) and r['aid']>0: actions.append('study')
            # A synthetic later opportunity, independent of HS historical admission.
            # Its qualification derives from a committed study fact, not a display label.
            prior={e['action']:e for e in r['events']}
            later_open=later_offer and later_known and later_capacity and contact and not r['ended']
            if later_open and t+2<=r['assist_due'] and 'study' in prior and 'assist_request' not in prior:
                actions.append('assist_request')
            if later_open and t+1<=r['assist_due'] and prior.get('assist_request',{}).get('response')=='accepted' and 'assist_perform' not in prior:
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
            elif policy=='explore' and 'inquire' in actions and 'work' not in actions:
                # No work-versus-inquiry conflict: follow the synthetic exploration policy
                # without manufacturing a choice prompt or requiring an unrelated wage.
                action='inquire'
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
            if action=='work': income=3;r['employer_stock']-=income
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
            r['events'].append(dict(eventId=len(r['events'])+1,causalRefs=refs,legalActions=actions,response=response,goal=goal,goalReason=goal_reason,due=r['assist_due'] if action=='assist_request' and response=='accepted' else None,t=t,action=action,before=before,income=income,transfer=transfer,cost=cost,used=used,after=r['stock'],npc_before=npc_before,npc_after=r['npc_stock'],employer_before=employer_before,employer_after=r['employer_stock']))
            assert employer_before-income==r['employer_stock']>=0
            assert before+npc_before+employer_before-cost-used==r['stock']+r['npc_stock']+r['employer_stock']
            r['t']+=1
            if r['t']==r['limit']:
                r['ended']=True
                # Same ledger: the last committed interval carries the synthetic
                # lifecycle boundary evidence; never infer death from coverage.
                terminal=dict(reason='synthetic_lifespan',at=r['t'],source=r['events'][-1]['eventId'])
                r['events'][-1]['terminal']=terminal
                r['terminal']=deepcopy(terminal)
        return r
    a=simulate('explore');b=simulate('work')
    assert a['ended'] and b['ended'] and a['skill']==1 and b['skill']==0 and a['unmet']>b['unmet']
    for kwargs in [dict(),dict(contact=False),dict(willing=False),dict(scope=False),dict(capacity=0),dict(work=False)]:
        for policy in ('explore','work'):
            r=simulate(policy,**kwargs)
            assert r['ended'] and len(r['prompts'])<=1 and sum(e['action']=='request' for e in r['events'])<=1
            assert all(e['before']+e['income']+e['transfer']-e['cost']-e['used']==e['after']>=0 and e['npc_before']-e['transfer']==e['npc_after']>=0 for e in r['events'])
            if kwargs==dict(work=False) and policy=='explore':
                assert r['skill']==1 and not r['prompts']
            elif kwargs: assert r['skill']==0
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
    # Finite payer funds: work demand alone cannot mint a wage. This is the
    # fixture's immediate-payment action, not a production rule for all labor.
    exhausted=simulate('autonomous',contact=False,employer_stock=3)
    assert sum(e['income'] for e in exhausted['events'])==3 and exhausted['employer_stock']==0
    assert exhausted['events'][0]['action']=='work'
    assert all('work' not in e['legalActions'] and e['income']==0 for e in exhausted['events'][1:])
    no_funds=simulate('autonomous',contact=False,employer_stock=2)
    assert no_funds['employer_stock']==2 and all(e['income']==0 for e in no_funds['events'])
    paid_once=simulate('autonomous',contact=False,employer_stock=3,coverage=1)
    assert digest(exhausted)==digest(simulate('autonomous',contact=False,saved=json.loads(digest(paid_once))))
    # Missing payment capacity does not disable unrelated, otherwise valid learning.
    no_wage_learning=simulate('explore',employer_stock=0)
    assert no_wage_learning['skill']==1 and not no_wage_learning['prompts']
    assert no_wage_learning['events'][0]['action']=='inquire' and all(e['income']==0 for e in no_wage_learning['events'])
    no_wage_partial=simulate('explore',employer_stock=0,coverage=2)
    assert digest(no_wage_learning)==digest(simulate('explore',saved=json.loads(digest(no_wage_partial))))
    print('PASS: finite synthetic payer, balanced wage transfer, depletion, replay and unrelated learning; NOT_RUNTIME_APPROVAL')
    # Mixed applicability: a blocked study rule must not disable unrelated work.
    only_work=simulate('explore',place='B')
    assert only_work['skill']==0 and not any(e['action']=='request' for e in only_work['events'])
    assert any(e['action']=='work' for e in only_work['events'])
    worker=simulate('explore',role='worker')
    assert worker['skill']==0 and any(e['income'] for e in worker['events'])
    no_work=simulate('explore',scopes={'HS-03':default_scopes['HS-03']})
    assert no_work['skill']==1 and not no_work['prompts'] and not any(e['income'] for e in no_work['events'])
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
    # One continuous trajectory from frozen entry through stage transitions,
    # an open obligation, synthetic natural terminal and current-family grant.
    def stage_view(r):
        events={e['action']:e for e in r['events']}
        pledge=events.get('assist_request',{})
        state=None
        if pledge.get('response')=='accepted':
            state='FULFILLED' if 'assist_perform' in events else ('EXPIRED_UNFULFILLED' if r['t']>=pledge['due'] else 'OPEN')
        stage='cooperation' if state else ('development' if 'study' in events else 'livelihood')
        return dict(stage=stage,obligation=state,due=pledge.get('due'),runId=r['identity']['id'],time=r['t'])
    canon=family();before_family=digest(canon)
    frozen=enter(canon,'CONTINUOUS','A',0)
    identity={k:frozen[k] for k in ('id','actor','start','limit','trait')}
    args=dict(starting_stock=12,household_need=1,later_offer=True,identity=identity,assist_due=7)
    first=simulate('autonomous',coverage=4,**args)
    before=digest(first);assert stage_view(first)['stage']=='development' and digest(first)==before
    pledge=simulate('autonomous',saved=json.loads(digest(first)),later_offer=True,coverage=5)
    before=digest(pledge);assert stage_view(pledge)==dict(stage='cooperation',obligation='OPEN',due=7,runId='CONTINUOUS',time=5)
    assert digest(pledge)==before and digest(canon)==before_family
    assert pledge['identity']==identity and pledge['events'][:len(first['events'])]==first['events']
    assert settle(canon,dict(id=identity['id'],actor=identity['actor'],ended=False,done=True),True)=='BLOCKED_DECISION'
    assert digest(canon)==before_family
    # A temporary lack of capacity crosses the stage boundary without changing
    # the original commitment or giving a new life identity.
    delayed=simulate('autonomous',saved=pledge,later_offer=True,later_capacity=False,coverage=6)
    assert stage_view(delayed)['obligation']=='OPEN' and delayed['terminal'] is None
    assert delayed['identity']==identity and delayed['assist_due']==7 and delayed['skill']==1
    paused=deepcopy(delayed)
    assert digest(simulate('autonomous',saved=paused,later_offer=True,coverage=6))==digest(delayed)
    # Canonical family advances independently while the local run is paused.
    assert sync(canon,8,8)=='OK'
    current_family=digest(canon);assert digest(delayed)==digest(paused)
    finish=simulate('autonomous',saved=json.loads(digest(delayed)),later_offer=True)
    same=simulate('autonomous',saved=delayed,later_offer=True)
    assert digest(finish)==digest(same)
    assert finish['identity']==identity and finish['ended'] and stage_view(finish)['obligation']=='FULFILLED'
    assert finish['terminal']['at']==identity['limit'] and finish['events'][-1]['terminal']==finish['terminal']
    assert finish['events'][:len(delayed['events'])]==delayed['events']
    performed=next(e for e in finish['events'] if e['action']=='assist_perform')
    accepted=next(e for e in finish['events'] if e['action']=='assist_request')
    assert performed['t']+1==accepted['due'] and accepted['eventId'] in performed['causalRefs']
    assert digest(canon)==current_family
    # Expiry does not erase the learned fact or grant a success at terminal.
    expired=simulate('autonomous',saved=pledge,later_offer=True,later_capacity=False)
    assert expired['ended'] and stage_view(expired)['obligation']=='EXPIRED_UNFULFILLED'
    assert expired['skill']==1 and not any(e['action']=='assist_perform' for e in expired['events'])
    # Existing isolated settlement policy, only from actual completed cooperation.
    receipt=dict(id=identity['id'],actor=identity['actor'],ended=bool(finish['terminal']),done=any(e['action']=='assist_perform' for e in finish['events']))
    assert settle(canon,receipt,False)=='BLOCKED_DECISION' and digest(canon)==current_family
    assert settle(canon,receipt,True)==[3,1] and settle(canon,receipt,True)==[3,1]
    assert canon['clock']==8 and canon['people']==json.loads(current_family)['people'] and canon['events']==json.loads(current_family)['events']
    assert canon['resource']==13 and canon['fame']==3
    next_run=enter(canon,'NEXT-CONTINUOUS','C',0)
    assert next_run['actor']=='C' and next_run['start']==8 and next_run['skill']==0 and not next_run['events']
    # Same entry parameters and legal commands, uninterrupted vs serialized.
    continuous=simulate('autonomous',**args)
    assert digest(continuous)==digest(simulate('autonomous',saved=json.loads(digest(pledge)),later_offer=True))
    assert digest(finish)==digest(simulate('autonomous',saved=json.loads(digest(delayed)),later_offer=True))
    print('PASS: continuous entry, study, stage projection, open obligation, expiry/recovery, synthetic lifespan, current-family settlement and next generation; TEST_ONLY')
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

# Shared time and material competition; isolated TEST_ONLY deadline policy.
def verify_parallel_deadlines():
    def event(r, kind, refs=(), **data):
        eid=len(r['events'])+1
        r['events'].append(dict(eventId=eid,t=r['t'],kind=kind,causalRefs=list(refs),**data))
        return eid
    def initial(stock=2, deadline=3, boundary='inclusive_finish_first'):
        r=dict(t=0,stock=stock,initialStock=stock,busy=None,events=[],obligations={},boundary=boundary,npcStock=1)
        for ident,recipient in [('care','B'),('repair','C')]:
            eid=event(r,'initial_accepted_commitment',task=ident,actor='A',recipient=recipient,due=deadline)
            r['obligations'][ident]=dict(due=deadline,state='OPEN',source=eid,recipient=recipient)
        return r
    def options(r):
        if r['busy'] or r['boundary']!='inclusive_finish_first': return []
        return sorted(k for k,o in r['obligations'].items()
                      if o['state']=='OPEN' and r['t']+2<=o['due'] and r['stock']>=1)
    def start(r, task, *, accepted=None):
        if r['boundary']!='inclusive_finish_first': return 'BLOCKED_POLICY'
        if r['busy']: return 'ILLEGAL'
        if task=='prepare':
            duration=4; cost=0; refs=[]
        elif task=='amend_repair':
            o=r['obligations']['repair']
            if o['state']!='OPEN' or r['t']+1>o['due'] or accepted is None: return 'ILLEGAL'
            duration=1; cost=0; refs=[o['source']]
        elif task in options(r):
            duration=2; cost=1; refs=[r['obligations'][task]['source']]
        else: return 'ILLEGAL'
        r['stock']-=cost
        eid=event(r,'start',refs,task=task,cost=cost,ends=r['t']+duration)
        r['busy']=dict(task=task,end=r['t']+duration,source=eid,accepted=accepted)
        return 'OK'
    def advance(r,target):
        if r['boundary']!='inclusive_finish_first': return 'BLOCKED_POLICY'
        assert target>=r['t']
        while r['t']<target:
            r['t']+=1
            # Independent NPC action occurs even while A is preparing/working.
            if r['t']==1 and r['npcStock']:
                r['npcStock']-=1
                event(r,'npc_own_action',actor='D',cost=1)
            b=r['busy']
            if b and b['end']==r['t']:
                task=b['task']
                if task=='amend_repair':
                    o=r['obligations']['repair']
                    if b['accepted'] and o['state']=='OPEN':
                        eid=event(r,'amend_accepted',[b['source'],o['source']],task='repair',oldDue=o['due'],newDue=5)
                        o.update(due=5,source=eid)
                    else: event(r,'amend_refused',[b['source'],o['source']],task='repair')
                elif task in r['obligations']:
                    o=r['obligations'][task]
                    assert o['state']=='OPEN' and r['t']<=o['due']
                    o.update(state='FULFILLED',result=event(r,'fulfilled',[b['source'],o['source']],task=task))
                else: event(r,'prepared',[b['source']],task=task)
                r['busy']=None
            # Frozen synthetic boundary: completion at due time precedes expiry.
            for task,o in sorted(r['obligations'].items()):
                if o['state']=='OPEN' and r['t']>=o['due']:
                    o.update(state='EXPIRED_UNFULFILLED',result=event(r,'expired',[o['source']],task=task))
        return 'OK'
    def outcome(r): return {k:o['state'] for k,o in r['obligations'].items()}
    def schedule(first=None, stock=2, deadline=3):
        r=initial(stock,deadline)
        assert start(r,first or options(r)[0])=='OK'
        before=digest(r);assert start(r,'repair')=='ILLEGAL' and digest(r)==before
        advance(r,2)
        if options(r): assert start(r,options(r)[0])=='OK'
        advance(r,5)
        return r
    a=schedule('care');b=schedule('repair')
    assert outcome(a)==dict(care='FULFILLED',repair='EXPIRED_UNFULFILLED')
    assert outcome(b)==dict(care='EXPIRED_UNFULFILLED',repair='FULFILLED')
    assert digest(a)==digest(schedule())  # no player input: stable test order
    both=schedule('care',deadline=5)
    assert set(outcome(both).values())=={'FULFILLED'} and both['stock']==0
    scarce=schedule('care',stock=1,deadline=5)
    assert outcome(scarce)==outcome(a) and scarce['stock']==0
    amended=initial();assert start(amended,'amend_repair',accepted=True)=='OK';advance(amended,1)
    assert amended['obligations']['repair']['due']==5
    assert start(amended,'care')=='OK';advance(amended,3)
    assert amended['obligations']['care']['state']=='FULFILLED'  # exact boundary
    assert start(amended,'repair')=='OK';advance(amended,5)
    assert set(outcome(amended).values())=={'FULFILLED'}
    rejected=initial();assert start(rejected,'amend_repair',accepted=False)=='OK';advance(rejected,1)
    assert rejected['obligations']['repair']['due']==3
    assert start(rejected,'care')=='OK';advance(rejected,3);advance(rejected,5)
    assert outcome(rejected)==outcome(a)
    prep=initial();assert start(prep,'prepare')=='OK'
    frozen=digest(prep);assert start(prep,'care')=='ILLEGAL' and digest(prep)==frozen
    advance(prep,2);mid=json.loads(digest(prep));advance(prep,5)
    advance(mid,3);assert mid['busy'] and set(outcome(mid).values())=={'EXPIRED_UNFULFILLED'}
    advance(mid,5);assert digest(mid)==digest(prep)
    assert any(e['kind']=='npc_own_action' and e['t']==1 for e in prep['events'])
    assert any(e['kind']=='prepared' and e['t']==4 for e in prep['events'])
    late=initial();advance(late,2);before=digest(late)
    assert start(late,'care')=='ILLEGAL' and digest(late)==before
    missing=initial(boundary=None);before=digest(missing)
    assert start(missing,'care')==advance(missing,2)=='BLOCKED_POLICY' and digest(missing)==before
    for r in (a,b,both,scarce,amended,rejected,prep):
        assert r['stock']==r['initialStock']-sum(e.get('cost',0) for e in r['events'] if e['kind']=='start')>=0
        assert all(all(x<e['eventId'] for x in e['causalRefs']) for e in r['events'])
        starts=[e for e in r['events'] if e['kind']=='start']
        assert all(x['ends']<=y['t'] for x,y in zip(starts,starts[1:]))
    print('PASS: shared time/material, two obligations, accepted/refused amendment, exact/late deadline, intermediate NPC event, segmented resume; TEST_ONLY')

if __name__=='__main__': verify_parallel_deadlines()

# Third-party capacity and directional knowledge; synthetic finite labor only.
def verify_social_causality():
    def initial(capacity=1, demand=True):
        return dict(t=0,initialCapacity=capacity,remaining=capacity,commitments={},events=[],
                    known={k:[] for k in ('A','B','C','D')},messages=[],needs={'A':True,'C':demand})
    def fact(r,kind,actors,refs=(),**data):
        eid=len(r['events'])+1
        r['events'].append(dict(eventId=eid,t=r['t'],kind=kind,actors=actors,causalRefs=list(refs),**data))
        for actor in actors: r['known'][actor].append(eid)
        return eid
    def get(r,eid): return r['events'][eid-1]
    def free(r): return r['remaining']-sum(o['state']=='OPEN' for o in r['commitments'].values())
    def request(r,actor,willing=True):
        # C can ask without knowing B's private capacity; demand is not a promise.
        if not r['needs'][actor] or actor in r['commitments']: return 'ILLEGAL'
        asked=fact(r,'request',[actor,'B'],requester=actor)
        accepted=free(r)>0 and willing
        # Public response contains no hidden allocation causes.
        eid=fact(r,'accepted' if accepted else 'refused',[actor,'B'],[asked],requester=actor)
        if accepted: r['commitments'][actor]=dict(state='OPEN',source=eid)
        return 'accepted' if accepted else 'refused'
    def fulfill(r,actor):
        o=r['commitments'].get(actor)
        if not o or o['state']!='OPEN' or r['remaining']<1: return 'ILLEGAL'
        r['remaining']-=1;r['needs'][actor]=False
        eid=fact(r,'fulfilled',[actor,'B'],[o['source']],requester=actor,provider='B')
        o.update(state='FULFILLED',result=eid)
        return eid
    def observe(r,actor,eid,witness):
        if not witness or get(r,eid)['kind']!='fulfilled': return 'ILLEGAL'
        if eid in r['known'][actor]: return 'ALREADY_KNOWN'
        fact(r,'observed',[actor],[eid],original=eid)
        r['known'][actor].append(eid)
        return 'OK'
    def send(r,sender,recipient,eid,arrives,channel=True):
        if not channel or eid not in r['known'][sender] or arrives<=r['t']: return 'ILLEGAL'
        if get(r,eid)['kind']!='fulfilled': return 'ILLEGAL'
        sent=fact(r,'sent',[sender],[eid],original=eid,recipient=recipient,arrives=arrives)
        r['messages'].append(dict(sender=sender,recipient=recipient,original=eid,source=sent,arrives=arrives,delivered=False))
        return 'OK'
    def advance(r,target):
        assert target>=r['t']
        for t in range(r['t']+1,target+1):
            r['t']=t
            for msg in r['messages']:
                if not msg['delivered'] and msg['arrives']==t:
                    k=msg['recipient']; eid=msg['original']
                    fact(r,'received',[k],[msg['source'],eid],original=eid,sender=msg['sender'])
                    if eid not in r['known'][k]: r['known'][k].append(eid)
                    msg['delivered']=True
    def reliability(r,observer,subject):
        # Evidence is directional and deduplicated by the original fact.
        if observer==subject:return []
        return sorted({eid for eid in r['known'][observer]
                       if get(r,eid)['kind']=='fulfilled' and get(r,eid)['provider']==subject})
    def visible(r,actor):
        # Filter before projection: hidden events and references do not leak.
        allowed=set(r['known'][actor])
        return [dict(e,causalRefs=[ref for ref in e['causalRefs'] if ref in allowed])
                for e in r['events'] if e['eventId'] in allowed]
    open_only=initial();assert request(open_only,'A')=='accepted'
    assert free(open_only)==0 and open_only['remaining']==1 and open_only['needs']['A']
    assert reliability(open_only,'A','B')==reliability(open_only,'C','B')==[]
    assert request(open_only,'C')=='refused'
    assert len(open_only['commitments'])==1
    base=initial();assert request(base,'A')=='accepted';source=fulfill(base,'A')
    assert base['remaining']==free(base)==0 and not base['needs']['A'] and base['needs']['C']
    assert reliability(base,'A','B')==[source] and reliability(base,'B','A')==[]
    seen,delayed,unaware=[deepcopy(base) for _ in range(3)]
    assert observe(seen,'C',source,True)=='OK'
    assert send(delayed,'A','C',source,2)=='OK'
    prior=digest(unaware)
    assert observe(unaware,'C',source,False)==send(unaware,'C','D',source,2)=='ILLEGAL'
    assert digest(unaware)==prior
    for r in (seen,delayed,unaware):
        assert request(r,'C')=='refused'  # same actual capacity, independent of knowledge
        assert len(r['commitments'])==1 and r['needs']['C']
    assert reliability(seen,'C','B')==[source] and reliability(delayed,'C','B')==reliability(unaware,'C','B')==[]
    assert source not in [e['eventId'] for e in visible(delayed,'C')]
    assert all(source not in e['causalRefs'] for e in visible(unaware,'C'))
    # Delay and retransmission retain one original item of evidence.
    assert send(delayed,'B','C',source,3)=='OK'
    advance(delayed,1);saved=json.loads(digest(delayed))
    assert reliability(delayed,'C','B')==[]
    advance(delayed,2);assert reliability(delayed,'C','B')==[source]
    advance(delayed,3);advance(saved,3);assert digest(delayed)==digest(saved)
    assert reliability(delayed,'C','B')==[source] and reliability(delayed,'D','B')==[]
    assert sum(e['kind']=='received' for e in visible(delayed,'C'))==2
    # With actual surplus, a subsequent request may succeed, not automatically.
    spare=initial(2);assert request(spare,'A')=='accepted';fulfill(spare,'A')
    assert 'C' not in spare['commitments'] and request(spare,'C')=='accepted'
    assert spare['needs']['C'] and spare['remaining']==1 and free(spare)==0
    fulfill(spare,'C');assert not spare['needs']['C'] and spare['remaining']==0
    unwilling=initial(2);assert request(unwilling,'A')=='accepted';fulfill(unwilling,'A')
    assert request(unwilling,'C',False)=='refused' and unwilling['remaining']==1
    first_refused=initial();assert request(first_refused,'A',False)=='refused'
    assert request(first_refused,'C')=='accepted';fulfill(first_refused,'C')
    no_need=initial(2,False);assert request(no_need,'A')=='accepted';fulfill(no_need,'A')
    before=digest(no_need);assert request(no_need,'C')=='ILLEGAL' and digest(no_need)==before
    for r in (open_only,seen,delayed,unaware,spare,unwilling,first_refused,no_need):
        assert r['remaining']==r['initialCapacity']-sum(e['kind']=='fulfilled' for e in r['events'])
        assert free(r)>=0
        assert all(all(x<e['eventId'] for x in e['causalRefs']) for e in r['events'])
        for actor in r['known']:
            assert all(all(x in r['known'][actor] for x in e['causalRefs']) for e in visible(r,actor))
    print('PASS: third-party capacity vs knowledge, directional memory, delayed/duplicate evidence, independent later request and resume; TEST_ONLY')

if __name__=='__main__': verify_social_causality()
