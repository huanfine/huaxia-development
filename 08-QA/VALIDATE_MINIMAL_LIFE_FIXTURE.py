#!/usr/bin/env python3
"""TEST_ONLY: executable reference fixture, not production engine or historical data."""
from dataclasses import dataclass, field, asdict
from copy import deepcopy
import json

@dataclass
class Family:
    clock: int = 0
    resource: int = 10
    fame: int = 2
    members: tuple = ('actor-A', 'actor-B')
    used: set = field(default_factory=set)
    receipts: dict = field(default_factory=dict)

@dataclass
class Run:
    run_id: str
    actor: str
    start: int
    npc_capacity: int
    info_available: bool
    t: int = 0
    known: bool = False
    prepared: bool = False
    completed: bool = False
    ended: bool = False
    facts: list = field(default_factory=list)
    def fact(self, event, **payload):
        self.facts.append(dict(id=len(self.facts)+1, parents=[len(self.facts)] if self.facts else [], time=self.t, domain='RUN', event=event, **payload))
    def available(self):
        if self.ended or self.t >= 3 or self.completed: return []
        return ['request','wait'] + (['inquire'] if not self.known else []) + (['prepare'] if self.known and not self.prepared else [])
    def act(self, action):
        if action not in self.available(): return False
        self.t += 1
        if action == 'inquire':
            self.known = self.info_available
            self.fact('information_received' if self.known else 'information_unavailable')
        elif action == 'prepare':
            self.prepared=True; self.fact('condition_prepared')
        elif action == 'request':
            # NPC evaluates its own hard capacity and known terms, not a prewritten ending.
            accept = self.npc_capacity >= 1 and (self.prepared or self.npc_capacity >= 2)
            self.fact('request_accepted' if accept else 'request_refused')
            if accept:
                self.npc_capacity -= 1
                self.completed=True; self.fact('obligation_fulfilled')
        else: self.fact('time_passed')
        return True
    def finish_fixture(self):
        # Explicit test-only terminal input; does not model natural lifespan.
        self.ended=True; self.fact('fixture_terminal')
    def visible(self):
        return {'t':self.t,'known':self.known,'prepared':self.prepared,'facts':deepcopy(self.facts),'options':self.available()}

def enter(f, ident, capacity=1, info=True):
    return Run(ident, f.members[0], f.clock, capacity, info)

def settle(f, run, policy):
    if not run.ended or not policy: return 'BLOCKED_DECISION'
    if run.run_id in f.receipts: return f.receipts[run.run_id]
    key=(run.actor, 'fixture-season', 'obligation')
    delta=(3,1) if run.completed and key not in f.used else (0,0)
    if delta!=(0,0): f.used.add(key)
    f.resource+=delta[0]; f.fame+=delta[1]; f.receipts[run.run_id]=delta
    return delta

def execute(f, ident, actions, capacity=1, info=True, restore=False):
    r=enter(f,ident,capacity,info)
    for i,action in enumerate(actions):
        assert r.act(action), action
        if restore and i==0: r=Run(**json.loads(json.dumps(asdict(r))))
    r.finish_fixture(); return r

def main():
    f=Family(); original=(f.members,f.clock,f.resource,f.fame)
    a=execute(f,'A',['request']); b=execute(f,'B',['inquire','prepare','request']); c=execute(f,'C',['inquire','prepare','request'],0); d=execute(f,'D',['request'],2)
    assert not a.completed and b.completed and not c.completed and d.completed
    print('PASS: preparation changes outcome; NPC capacity independently constrains; direct action can succeed')
    e=execute(f,'B',['inquire','prepare','request'],restore=True)
    assert asdict(b)==asdict(e)
    print('PASS: deterministic replay and serialized resume')
    x=enter(f,'X',info=False); assert x.act('inquire') and not x.known; before=asdict(x); assert not x.act('prepare') and asdict(x)==before; assert 'npc_capacity' not in x.visible()
    print('PASS: unavailable information blocks preparation; visible projection excludes hidden capacity')
    y=enter(f,'Y'); assert y.act('wait') and y.act('wait') and y.act('wait'); before=asdict(y); assert not y.act('request') and asdict(y)==before
    print('PASS: deadline and invalid-action atomicity')
    assert (f.members,f.clock,f.resource,f.fame)==original
    assert settle(f,b,False)=='BLOCKED_DECISION' and (f.resource,f.fame)==(10,2)
    assert settle(f,b,True)==(3,1) and settle(f,b,True)==(3,1) and (f.resource,f.fame)==(13,3)
    assert settle(f,d,True)==(0,0) and (f.resource,f.fame)==(13,3)
    assert (f.members,f.clock)==original[:2]
    next_run=enter(f,'NEXT'); assert next_run.start==f.clock and next_run.actor==b.actor and not next_run.prepared
    print('PASS: world/family isolation, unapproved settlement blocked, run retry and repeated achievement idempotency, next entry')
    print('TEST_ONLY fixture complete; no natural lifespan, history, real NPC engine, production economy, UI, concurrency or public verification tested')
if __name__=='__main__': main()

# Interaction continuity: reuse Run.act, facts and availability, not a new game engine.
def verify_intervention_continuity():
    def initial(capacity=1, info=True, reachable=True):
        return dict(run=asdict(enter(Family(),'GATE',capacity,info)),reachable=reachable,
                    version=0,pending=None,prompts=0,receipts={},npcTicks=0)
    def run(s): return Run(**deepcopy(s['run']))
    def key(s):
        r=run(s)
        return ['request','wait'] if s['reachable'] and 'request' in r.available() else (['wait'] if 'wait' in r.available() else [])
    def view(s):
        r=run(s)
        # Before the synthetic opportunity opens, only known ordinary intent is projected.
        return dict(t=r.t,nextIntent='wait' if r.t<2 else None,prepared=r.prepared,
                    pending=deepcopy(s['pending']),journal=deepcopy(r.facts))
    def commit(s,action):
        r=run(s);assert r.act(action)
        s['npcTicks']+=1
        r.fact('npc_ordinary_progress',tick=s['npcTicks'])
        if r.t==2: r.fact('opportunity_open')
        s['run']=asdict(r);s['version']+=1
    def gate(s):
        r=run(s)
        if r.t!=2 or not any(e['event']=='opportunity_open' for e in r.facts): return None
        actions=key(s)
        if s['pending'] and s['pending']['options']!=actions: s['pending']=None
        if len(actions)<2: return None
        if s['pending'] is None:
            s['prompts']+=1
            s['pending']=dict(id='G'+str(s['prompts']),options=actions,version=s['version'])
        else: s['pending']['version']=s['version']
        return deepcopy(s['pending'])
    def advance(s):
        r=run(s)
        if r.t>=3 or r.completed: return 'DONE'
        if gate(s): return 'PENDING'
        if 'wait' not in r.available(): return 'NO_ACTION'
        commit(s,'wait');return 'OK'
    def prepare(s,action):
        r=run(s)
        if s['pending'] or r.t>=2 or action not in ('inquire','prepare') or action not in r.available():return 'ILLEGAL'
        commit(s,action);return 'OK'
    def confirm(s,cmd,decision,version,action):
        fingerprint=[decision,version,action]
        if cmd in s['receipts']:
            receipt=s['receipts'][cmd]
            return receipt['result'] if receipt['fingerprint']==fingerprint else 'KEY_CONFLICT'
        p=s['pending']
        if not p or p['id']!=decision or s['version']!=version or action not in p['options'] or action not in key(s): return 'ILLEGAL'
        commit(s,action);s['pending']=None
        s['receipts'][cmd]=dict(fingerprint=fingerprint,result='OK')
        return 'OK'
    def correction(s,reachable):
        # Explicit TEST_ONLY correction of current local input, not clock-driven
        # NPC progress during pause or a write from the canonical family.
        r=run(s);r.fact('reachability_corrected',reachable=reachable)
        s['run']=asdict(r);s['reachable']=reachable;s['version']+=1;gate(s)
    def at_gate(s,prepared=False):
        if prepared:
            assert prepare(s,'inquire')==prepare(s,'prepare')=='OK'
        else:
            for _ in range(2):
                before=deepcopy(s);assert view(s)['nextIntent']=='wait' and s==before
                assert advance(s)=='OK'
        assert advance(s)=='PENDING'
        return s
    def choose(s,action,cmd='C'):
        p=s['pending'];return confirm(s,cmd,p['id'],p['version'],action)
    active=at_gate(initial(),True);observed=at_gate(initial());late=deepcopy(observed)
    assert active['run']['prepared'] and not observed['run']['prepared']
    assert active['npcTicks']==observed['npcTicks']==2
    # Observation, preview, close/reopen and serialization are read-only.
    frozen=deepcopy(observed);world=Family()
    for _ in range(3):
        assert view(observed)['pending']==frozen['pending']
        assert advance(observed)=='PENDING' and observed==frozen
    world.clock+=7
    assert observed==frozen and world.clock==7
    restored=json.loads(json.dumps(observed))
    assert advance(restored)=='PENDING' and restored==frozen and restored['prompts']==1
    p=restored['pending'];before=deepcopy(restored)
    assert confirm(restored,'bad',p['id'],p['version']-1,'request')=='ILLEGAL' and restored==before
    assert choose(active,'request')=='OK' and active['run']['completed']
    assert choose(late,'request')=='OK' and not late['run']['completed']
    assert choose(observed,'wait')=='OK'
    assert choose(restored,'wait')=='OK' and restored==observed
    assert not any(e['event'].startswith('request_') for e in observed['run']['facts'])
    before=deepcopy(restored)
    assert confirm(restored,'C',p['id'],p['version'],'wait')=='OK' and restored==before
    assert confirm(restored,'C',p['id'],p['version'],'request')=='KEY_CONFLICT' and restored==before
    assert active['npcTicks']==late['npcTicks']==observed['npcTicks']==3
    blocked=at_gate(initial(0),True);assert choose(blocked,'request')=='OK' and not blocked['run']['completed']
    direct=at_gate(initial(2));assert choose(direct,'request')=='OK' and direct['run']['completed']
    # One remaining legal route never creates a fake second option.
    single=initial(reachable=False);assert advance(single)==advance(single)==advance(single)=='OK'
    assert single['prompts']==0 and single['pending'] is None
    stale=at_gate(initial());old=deepcopy(stale['pending'])
    correction(stale,False);before=deepcopy(stale)
    assert stale['pending'] is None and stale['prompts']==1
    assert confirm(stale,'old',old['id'],old['version'],'request')=='ILLEGAL' and stale==before
    assert advance(stale)=='OK' and stale['prompts']==1
    changed=at_gate(initial());old=deepcopy(changed['pending'])
    correction(changed,False);correction(changed,True)
    assert changed['prompts']==2 and changed['pending']['id']!=old['id']
    before=deepcopy(changed);assert confirm(changed,'old',old['id'],old['version'],'request')=='ILLEGAL' and changed==before
    # A non-material version change refreshes validation, not decision identity.
    same=at_gate(initial());old=deepcopy(same['pending'])
    same['version']+=1;assert advance(same)=='PENDING'
    assert same['prompts']==1 and same['pending']['id']==old['id']
    before=deepcopy(same);assert confirm(same,'old',old['id'],old['version'],'request')=='ILLEGAL' and same==before
    assert 'npc_capacity' not in view(same)
    print('PASS: same Run preparation/observation/late intervention, paused NPC clock, read-only preview/reopen, stale/duplicate commands, meaningful revalidation and single route; TEST_ONLY')

if __name__=='__main__': verify_intervention_continuity()
