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
