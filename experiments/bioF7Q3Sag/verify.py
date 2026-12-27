"""Healthy circuits pass; each new rule does only what it says, seen by hand on tiny circuits."""
from sag import *
bad = []
for A,G,K,rule,width,exc in [(128,8,4,'rule',32,.1),(48,8,48,'none',32,0),(32,32,4,'rule',32,0)]:
    X = world(3,A,G,K,.6,rule,exc=exc); m = Local(A,G,width,3,rho=.05); live([m],X,3,lambda i: (m.nap(1),bad.extend(audit(m)))); print(rule,'검수',bad or '통과',m.ev())
def meet(m,a,g,d,b,y):
    for i in range(40): m.step(*({0:((str(a),),(str(g),),(),()),d:((),(),(b,),()),d+9:((),(),(),(y,))}.get(i,((),(),(),()))))
def own(m,a): o,w = m.look(); return sorted(round(float(z),1) for x,z in zip(o,w) if x[0] == a)
# shed: many cues met once each on one branch, all in different company
for rho in (0,.1):
    m = Local(64,8,32,0,rho=rho); [meet(m,a,0,7,1,1) for a in range(40)]; n = len(m.look()[0]); [m.nap(1) for _ in range(5)]; print(f'한 가지에 단서 40개, 강하 {rho}: 접점 {n} → 다섯 밤 뒤 {len(m.look()[0])}')
# wake: a cue with nothing of its own stays dark at night
m = Local(64,8,32,0); [meet(m,a,g,7,g,1) for r in range(3) for a in range(6) for g in range(4)]; m.nap(3); b = m.ev()['밤에 켜짐']; e = [a for a in range(6) if own(m,a)]; m.nap(1); print('제 접점이 남은 단서',len(e),'/ 다음 밤에 켜진 횟수',m.ev()['밤에 켜짐']-b)
