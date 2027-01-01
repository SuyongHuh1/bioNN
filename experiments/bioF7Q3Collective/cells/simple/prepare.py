from pathlib import Path
import math
def get(x):return Path(x).read_text()
s=get('../../net.hpp')
def patch(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
patch('struct Net{',get('ops.hpp')+'\nstruct Net{')
patch('soft(x);','if(stage>=2)approx(x);else soft(x);')
patch('du[d]+=e[v]*w[v*D+d]', 'du[d]+=mul(e[v],w[v*D+d])')
patch('e[v]*ua[d]-((k.act','mul(e[v],ua[d])-mul((k.act')
patch('k.sure_))*w[v*D+d]', 'k.sure_),w[v*D+d])')
patch('dw[v*D+d]=lr*(mul','dw[v*D+d]=scaled(scale,lr,mul')
patch('du[d]=lr*(du','du[d]=scaled(scale,lr,du')
patch('k.age?max(0.f,min(1.f,q.lit/top[g]*(1+hm*N(r)))):1','stage==4?bucket(q.lit,top[g]):(stage==5?1:(k.age?max(0.f,min(1.f,q.lit/top[g]*(1+hm*N(r)))):1))')
s=s.replace('TABLE_VALUES',','.join(str(round(255*math.exp(-j/8))) for j in range(49)))
Path('net_simple.hpp').write_text(s)
v=get('../cycles/depart.hpp')
Path('fixed.hpp').write_text(v[v.index('struct Fixed'):])
