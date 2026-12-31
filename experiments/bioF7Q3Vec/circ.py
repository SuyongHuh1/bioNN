"""Q3-Vec with the parts that were still formulas made of things a circuit can do.
err: exact (softmax) | race: +1 on the line of what came, -1 on the line of the strongest other, nothing if what came is ahead by a margin. the same comparator decides whether to write and whether my own record may be let go
own: my own contacts, the count of agreements and the trace of time are devices and leaking capacitors too"""
import sys; from pathlib import Path; HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import devmix as dm, lifemix as lm, numpy as np
V=4; SPILL=dict(U=2.,R=1.5,pool=2.,gate=.3,hold=0.,hum=.3,flush=.3)
class Circ(dm.Dev):
    def __init__(s,W,seed,err='race',m=2.,size=.5,back='current',fore='current',slip=0.,own=False,near=1.,rivals='one',vos=0.,vg=0.,grain_=0.,free=1.7,wander=.1,**k): super().__init__(W,seed,**{**SPILL,**k}); s.err,s.m,s.size,s.back,s.fore,s.slip,s.own=err,m,size,back,fore,slip,own; s.near,s.rivals=near,rivals; s.bias=vos*s.r.standard_normal(V); s.gain=1+vg*s.r.standard_normal((2,V)); s.grain_=grain_; s.free,s.wander=free,wander; s.setup() if own else None
    def x(s,a,g):
        x=s.W[g]@s.u[a]; x=x if s.dv is None else x/(1+s.dv['rho']*(s.gu[a]*(1-s.dv['off'])+s.dv['off']).sum()); x=x+s.bias; return x+s.slip*s.r.standard_normal(V) if s.slip else x      # slip: how wrong the comparator may be, afresh each time
    def p(s,a,g): x=s.x(a,g); x=np.exp(x-x.max()); return x/x.sum()
    def ahead(s,a,g,y): x=s.x(a,g); o=x.copy(); o[y]=-1e9; r=int(o.argmax()); return x[y]-x[r],r
    def error(s,x,h,y):
        if s.err=='exact':      # transistors that share one source of current split it as softmax. each is a little off (bias, in units of the exponent), and so are the two mirrors that carry what came and what was said (gain)
            e=-s.p(x,h)*s.gain[0]; e[y]+=s.gain[1,y]; e=np.round(e/s.grain_)*s.grain_ if s.grain_ else e; return None if e[y]<s.gate else e
        d,r=s.ahead(x,h,y)
        if d>=s.m: return None
        z=s.size*(s.near if d>0 else 1.); e=np.zeros(V); e[y]=z      # behind: a full signal. ahead, but not by enough: near times that
        if s.rivals=='one': e[r]=-z
        else: x_=s.x(x,h); q=x_>x_[y]-s.m; q[y]=False; q[r]=True; e[q]=-z/q.sum()      # every answer that is not left far enough behind shares the blame
        return e
    def learn(s,x,h,y,cells=True,scale=1.):
        e=s.error(x,h,y)
        if e is None: return
        lr,ud,wd,co,_,_,_=s.k; lr=lr*scale; ua=s.u[x]; w=s.W[h]; du=e@w; du=du if s.back=='current' else np.sign(du)*(np.abs(du)>.1)*.3; uf=ua if s.fore=='current' else (ua>.3)*1.; dw=lr*(e[:,None]*uf-wd*w); dt=lr*(du-ud*ua-co)
        if s.dv is None: s.W[h]=w+dw; s.u[x]=np.maximum(ua+dt,0); return
        s.write(x,h,dw,dt)
    def write(s,x,h,dw,dt):
        d=s.dv; L=d['lev']; n=dw/s.R*L; nt=dt/s.U*L; n=n*(1+s.hum*s.r.standard_normal(n.shape)); nt=nt*(1+s.hum*s.r.standard_normal(nt.shape))
        q=s.aw[h]+n; n=np.where(np.abs(q)>=s.pool,np.trunc(q),0); s.aw[h]=q-n; q=s.au[x]+nt; q=np.where(s.gu[x]<=0,np.maximum(q,0),q); nt=np.where(np.abs(q)>=s.pool,np.trunc(q),0); s.au[x]=q-nt
        if n.any():
            P,M=s.gw[0,h],s.gw[1,h]; ps,ms=n>0,n<0; lowM=ps&(M>.5/L); lowP=ms&(P>.5/L); s.gw[0,h]=s.pulse(P,np.where(lowP,n,np.where(ps&~lowM,n,0)),s.zw[0,h],s.vw); s.gw[1,h]=s.pulse(M,np.where(lowM,-n,np.where(ms&~lowP,-n,0)),s.zw[1,h],s.vw); s.W[h]=s.R*((s.gw[0,h]-s.gw[1,h])*(1-d['off'])+s.ow[0,h]-s.ow[1,h])
        if nt.any(): s.gu[x]=s.pulse(s.gu[x],nt,s.zu[x],s.vt); s.u[x]=np.maximum(0,s.U*(s.gu[x]*(1-d['off'])+s.ou[x]))
    def said(s,a,g): return int(s.x(a,g).argmax())
    # ---- my own side, made of devices
    def setup(s):
        A,G=s.A,s.G; s.C=np.zeros((A,G,V)); s.Y=np.ones((A,G)); s.been=np.zeros((A,G),bool); s.tr=np.zeros((A,G)); s.rate=np.clip(s.fade*(1+(s.wander if s.dv else 0)*s.r.standard_normal((A,G))),.02,.5)
    def put(s,w,d):      # one contact moved by a wanted amount, written until it is there; the spread of the last pulse remains
        if s.dv is None: return min(1.,max(0.,w+d))
        L=s.dv['lev']; n=np.round(abs(d)*L)/L*np.sign(d); return min(1.,max(0.,w+n+np.hypot(s.dv['c2c'],s.dv['offs'])*s.r.standard_normal()))
    def event(s,a,g,y):
        if not s.own: return super().event(a,g,y)
        s.learn(a,g,y); c=s.C[a,g]; held=c.max()>.2
        if held or not s.been[a,g] or s.said(a,g)!=y:
            new=c[y]<=.2
            for v in range(V):
                if v==y: c[v]=s.put(c[v],.4)
                elif c[v]>.05: c[v]=s.put(c[v],-.4)
            if new: s.Y[a,g]=1.
        s.been[a,g]=True; s.tr[a,g]=1.
    def night(s):
        if not s.own: return super().night()
        ag=np.argwhere(s.been); top=s.tr.max(0); hum=.05*(s.wander>0) if s.dv else 0.; held=s.C.max(2)>.2
        for i in s.r.permutation(len(ag)):
            a,g=ag[i]; z=min(1.,s.tr[a,g]/max(top[g],1e-9)*(1+hum*s.r.standard_normal())); s.learn(a,g,int(s.C[a,g].argmax()) if held[a,g] else s.said(a,g),scale=max(0.,z))
        for a,g in np.argwhere(held):
            y=int(s.C[a,g].argmax()); d,_=s.ahead(a,g,y); same=d>0
            if (same and s.Y[a,g]>0) or (not same and s.Y[a,g]<1): s.Y[a,g]=s.put(s.Y[a,g],-s.dn if same else s.up)
            if d>=(s.m if s.err=='race' else s.free): s.C[a,g]=0.
        s.tr*=1-s.rate
        if s.dv is not None: s.spill(); s.au*=s.hold; s.aw*=s.hold
    def out(s):
        if not s.own: return super().out()
        P=np.einsum('ad,gvd->agv',s.u,s.W).argmax(2); k=(s.C.max(2)>.2)&(s.Y>.5); return np.where(k,s.C.argmax(2),P)
def run(W,dev='ideal',**k):
    m=Circ(W,W['s']+1,dv=dm.real(dev),**k); m.live(W['e1'],8); m.live([],20); m.late=True; m.live(W['e2'],2); m.live([],4); return m
from speak import WORLD
def cats(W):      # every cell of a repository world, not only the sixteen that are asked
    A,G=W['A'],W['G']; L=np.zeros((A,G),bool); H=L.copy(); c=L.copy(); c[:,W['ch']]=True
    for a,g,_ in W['e1']: L[a,g]=True
    for a,g,_ in W['e2']: H[a,g]=True
    return [L&~c,~L&~c,L&False,c&H,c&~H]
def f(job):
    n,s,devs,cfg=job; big=n in ('same','traits','face')
    if big: W=lm.make(n,s); sc=lambda P:lm.score(W,P)
    else: v=WORLD[n]; W=lm.qw.real(s,**v) if 'name' in v else lm.qw.world(s,**v); K=cats(W); sc=lambda P:[100*(P==W['Z'])[k].mean() if k.any() else np.nan for k in K]
    o={}
    for d in devs:
        o[d,'Q3']=sc(dm.q3dev(W,d))
        for m,k in cfg.items(): o[d,m]=sc(run(W,d,**k).out())
    return n,s,o
def table(J):
    from concurrent.futures import ProcessPoolExecutor
    import os
    with ProcessPoolExecutor(os.cpu_count()) as ex: return list(ex.map(f,J))
def show(R):
    S=[r for r in R if r[0] not in ('same','traits','face')]; g=lambda n:[r for r in R if r[0]==n]
    print(' '*40+'small: lived unliv heard unhrd |  same unliv exc unhrd | traits unliv exc unhrd |  face unliv exc unhrd')
    for k in R[0][2]: print(f'{k[0][:6]:7s}{k[1]:33s}'+' | '.join(''.join(f'{np.nanmean([o[k][i] for *_,o in Q]):7.1f}' for i in I) for Q,I in ((S,(0,1,3,4)),(g('same'),(1,2,4)),(g('traits'),(1,2,4)),(g('face'),(1,2,4))) if Q),flush=True)
