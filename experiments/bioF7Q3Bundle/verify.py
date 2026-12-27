"""The auditor must pass a healthy circuit and catch every planted fault."""
import copy
from bundle import *
from world import world, live
W = world(3,128,8,4,.6,'rule'); m = Bundle((7,21),(1,1),0,3,32); t = Seen((7,21),(1,1),0,3); live([m,t],W,3)
print('멀쩡한 회로', audit_bundle(m,t) or '통과', '| 묶음', len(m.mem), '구성원', len(m.bun)); a = sorted(m.bun)[3]; q = m.bun[a][0]; kq = sorted(m.by[q])[0]; own = next(k for k in sorted(m.str) if k[2][0] != 'Q')
def f1(x): x.mem[q].discard(a)
def f2(x): x.bun[a][1] = x.bun[a][2]+1
def f3(x): x.bun[a][0] = 'Q999'
def f4(x): x.cells[kq[0]]['a'].discard(kq[1:])
def f5(x): del x.mem[q]
def f6(x): x.met[a] = set()
def f7(x): x.wait['0','0'] = {(99999,7,q)}
def f8(x): x.flow['already wired'] -= 1
def f9(x): x.str[own][0] = 99
for i,f in enumerate([f1,f2,f3,f4,f5,f6,f7,f8,f9],1): x = copy.deepcopy(m); f(x); r = audit_bundle(x,t); print(f'고장 {i}', '잡음' if r else '놓침', r[:1])
