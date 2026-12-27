"""The auditor must pass a healthy circuit and catch every planted fault; every write must follow the arrivals it saw."""
import copy
from weight import *
from world import world, live
class Twin(Weight):
    """Keeps its own ledger: each signal that left must be answered exactly once, by coming true or by its trace dying."""
    ups = downs = 0
    def _move_w(s,h,i,up): s.ups += up; s.downs += not up; super()._move_w(h,i,up)
for kind in ('soft',4,2):
    for A,G,K,rule in [(128,8,4,'rule'),(48,8,48,'none'),(32,32,4,'rule')]:
        class M(Twin): pass
        M.kind = kind; W = world(3,A,G,K,.6,rule); m = M((7,21),(1,1),0,3,32); t = Seen((7,21),(1,1),0,3); b = []; live([m,t],W,3,lambda i: b.extend(audit_weight(m)))
        print(kind, rule, '검수', (b+audit_weight(m,t)) or '통과', '| 묶음', len(m.mem), '구성원', len(m.bun), '| 오름', m.ups, '내림', m.downs, '남은 흔적', len(m.stamp), len(m.wait))
        if (kind,rule,A) == ('soft','rule',128): m0,t0 = m,t
class M4(Weight): kind = 4
m4 = M4((7,21),(1,1),0,3,32); live([m4],world(3,128,8,4,.6,'rule'),3)
Q = sorted(m0.bun)[3]; own = next(k for k in sorted(m0.str) if k[2][0] != 'Q')
def f1(x): x.str[own][0] = 1.2
def f2(x): x.str[own][0] = x.floor
def f3(x): x.str[own][1] = 2
def f4(x): x.bun[Q][1] = -.1
def f5(x): x.hope['nobody','0'] = True
def f6(x): x.mem[x.bun[Q][0]].discard(Q)
def f7(x): x.flow['already wired'] -= 1
for i,f in enumerate([f1,f2,f3,f4,f5,f6,f7],1): x = copy.deepcopy(m0); f(x); r = audit_weight(x,t0); print(f'고장 {i}', '잡음' if r else '놓침', r[:1])
x = copy.deepcopy(m4); x.str[next(iter(sorted(x.str)))][0] = .6; r = audit_weight(x); print('고장 8', '잡음' if r else '놓침', r[:1])
