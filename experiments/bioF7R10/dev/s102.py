import sys;sys.path.insert(0,'/tmp')
from s10 import *
import re
L=[]
for f in('/tmp/s10.log','/tmp/s101.log'):
    for l in open(f):
        p=l.split()
        if p[0]=='3':L.append((int(p[1]),l.split('| ')[1].strip()))
L.sort(key=lambda t:-t[0]);L=[x for _,x in L[:10]]
def val(x):
    v=[]
    for s in range(11,19):
        c=go(CH,x,s);r=[sum(c[3:])/3 if c else -1]
        for A in(8,2):
            a=go(X(A),x,s);r.append(a[-1] if a else -1)
        v.append(r)
    m=[round(sum(t[i] for t in v)/8,1) for i in range(3)]
    print(min(m[0]-70,m[1]-80,m[2]-75),m,[tuple(map(round,t)) for t in v],'|',x,flush=True)
with ThreadPoolExecutor(2) as e:list(e.map(val,L))
print('END')
