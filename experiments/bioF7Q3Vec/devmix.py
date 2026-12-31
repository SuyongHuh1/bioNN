import sys; from pathlib import Path; HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import newsmix as nm, lifemix as lm, numpy as np
import broad
V=4; NEW=dict(let=.65,yield_=True,dn=1/6,up=1/12)
def real(n):
    if n=='ideal': return None
    n,*mod=n.split('|'); d=broad.dev(n,verify=3)
    for m in mod: k,v=m.split('='); d[k]=float(v)
    return d
class Dev(nm.Rel):
    """every contact is a device with a conductance between its floor and its ceiling, moved only by whole pulses. a tie is one device, a word is the difference of two
    vt/vw: is a tie / a word written until it reaches its target (then the steps are even, the spread remains). gate: nothing is written when what was said is this close to what came"""
    def __init__(s,W,seed,dv=None,U=3.,R=3.,vt=False,vw=True,gate=0.,pool=0.,lrx=1.,hold=1.,hum=0.,flush=0.,**k):
        super().__init__(W,seed,**{**NEW,**k}); s.dv=dv; s.U,s.R,s.vt,s.vw,s.gate=U,R,vt,vw,gate; s.np=0; s.pool=pool; s.hold,s.hum,s.flush=hold,hum,flush; s.nw=0; s.k=(s.k[0]*lrx,*s.k[1:]); s.au=np.zeros_like(s.u); s.aw=np.zeros_like(s.W)
        if dv is None: return
        r=s.r; a=s.u.shape; b=(2,)+s.W.shape; s.gu=np.clip(s.u/U,0,1); s.gw=np.stack([np.clip(s.W/R,0,1),np.clip(-s.W/R,0,1)]); s.zu=np.maximum(.2,1+dv['d2d']*r.standard_normal(a)); s.zw=np.maximum(.2,1+dv['d2d']*r.standard_normal(b)); s.ou=dv['off']*dv['d2d']*r.standard_normal(a); s.ow=dv['off']*dv['d2d']*r.standard_normal(b)
        s.u=np.maximum(0,U*(s.gu*(1-dv['off'])+s.ou)); s.W=R*((s.gw[0]-s.gw[1])*(1-dv['off'])+s.ow[0]-s.ow[1])
    def p(s,a,g):
        x=s.W[g]@s.u[a]
        if s.dv is not None: x=x/(1+s.dv['rho']*(s.gu[a]*(1-s.dv['off'])+s.dv['off']).sum())
        x=np.exp(x-x.max()); return x/x.sum()
    def pulse(s,w,n,z,ver):
        """n: signed number of pulses wanted (may be a fraction: then it is a chance)"""
        d=s.dv; m=np.abs(n); f=np.floor(m+1e-9); m=f if s.pool else f+(s.r.random(m.shape)<m-f); on=m>0
        if not on.any(): return w
        s.np+=int(m.sum()); s.nw+=int(on.sum()); sg=np.sign(n)
        if ver: q=w+sg*m/d['lev']+np.sqrt(d['c2c']**2+d['offs']**2)*s.r.standard_normal(w.shape)
        else:
            p=m*z/d['lev']; v=np.where(sg>0,d['nu'],d['nd']); a=np.maximum(.01,np.abs(v)); c=1-np.exp(-a)
            up=(1-(1-w*c)*np.exp(-a*p))/c; dn=np.where(v<0,1-(1-(1-(1-w)*c)*np.exp(-a*p*d['skew']))/c,(1-(1-w*c)*np.exp(a*p*d['skew']))/c); q=np.where(sg>0,up,dn)+d['c2c']*np.sqrt(m)*s.r.standard_normal(w.shape)
        return np.where(on,np.clip(q,0,1),w)
    def spill(s):      # before the rest is over: what is left on a capacitor is written as one pulse, with a chance equal to what is left
        d=s.dv; L=d['lev']; f=lambda q:np.sign(q)*((np.abs(q)>=s.flush)&(s.r.random(q.shape)<np.abs(q))); n=f(s.aw); P,M=s.gw; lowM=(n>0)&(M>.5/L); lowP=(n<0)&(P>.5/L)
        a=s.pulse(P,np.where(lowP,n,np.where((n>0)&~lowM,n,0)),s.zw[0],s.vw); b=s.pulse(M,np.where(lowM,-n,np.where((n<0)&~lowP,-n,0)),s.zw[1],s.vw); s.gw=np.stack([a,b]); s.gu=s.pulse(s.gu,f(s.au),s.zu,s.vt); s.aw[:]=0; s.au[:]=0
        s.u=np.maximum(0,s.U*(s.gu*(1-d['off'])+s.ou)); s.W=s.R*((s.gw[0]-s.gw[1])*(1-d['off'])+s.ow[0]-s.ow[1])
    def night(s):
        super().night()
        if s.flush and s.dv is not None: s.spill()
        s.au*=s.hold; s.aw*=s.hold      # what was gathered and not yet written leaks away
    def learn(s,x,h,y,cells=True,scale=1.):
        if s.dv is None and not s.gate: return super().learn(x,h,y,cells,scale)
        e=-s.p(x,h); e[y]+=1
        if e[y]<s.gate: return
        lr,ud,wd,co,_,_,_=s.k; lr=lr*scale; ua=s.u[x]; w=s.W[h]; du=e@w; dw=lr*(e[:,None]*ua-wd*w); dt=lr*(du-ud*ua-co)
        if s.dv is None: s.W[h]=w+dw; s.u[x]=np.maximum(ua+dt,0); return
        d=s.dv; L=d['lev']; n=dw/s.R*L; nt=dt/s.U*L
        if s.pool:      # what should change gathers beside the contact, and is written in one go once it is plain
            n=n*(1+s.hum*s.r.standard_normal(n.shape)) if s.hum else n; nt=nt*(1+s.hum*s.r.standard_normal(nt.shape)) if s.hum else nt; q=s.aw[h]+n; n=np.where(np.abs(q)>=s.pool,np.trunc(q),0); s.aw[h]=q-n; q=s.au[x]+nt; q=np.where(s.gu[x]<=0,np.maximum(q,0),q); nt=np.where(np.abs(q)>=s.pool,np.trunc(q),0); s.au[x]=q-nt
        P,M=s.gw[0,h],s.gw[1,h]; ps,ms=n>0,n<0; lowM=ps&(M>.5/L); lowP=ms&(P>.5/L)      # first take away from the other side, then add
        s.gw[0,h]=s.pulse(P,np.where(lowP,n,np.where(ps&~lowM,n,0)),s.zw[0,h],s.vw); s.gw[1,h]=s.pulse(M,np.where(lowM,-n,np.where(ms&~lowP,-n,0)),s.zw[1,h],s.vw)
        s.gu[x]=s.pulse(s.gu[x],nt,s.zu[x],s.vt); s.u[x]=np.maximum(0,s.U*(s.gu[x]*(1-d['off'])+s.ou[x])); s.W[h]=s.R*((s.gw[0,h]-s.gw[1,h])*(1-d['off'])+s.ow[0,h]-s.ow[1,h])
def run(W,dev='ideal',**k):
    m=Dev(W,W['s']+1,dv=real(dev),**k); m.live(W['e1'],8); m.live([],20); m.late=True; m.live(W['e2'],2); m.live([],4); return m
def q3dev(W,dev): return lm.q3p(W) if dev=='ideal' else lm.q3p(W,form=1,even=2,whole=1,**real(dev))
def one(job):
    kind,s,cfg,devs,wk=job; W=lm.make(kind,s,**wk); o={}
    for d in devs:
        if '|' not in d: o[f'{d} Q3']=lm.score(W,q3dev(W,d))
        for n,c in cfg.items(): m=run(W,d,**c); o[f'{d} {n}']=lm.score(W,m.out())+[m.np,m.nw/(m.u.size+2*m.W.size)]
    return kind,o
def table(kinds,seeds,cfg,devs,wk={}):
    from concurrent.futures import ProcessPoolExecutor
    import os
    with ProcessPoolExecutor(os.cpu_count()) as ex: return list(ex.map(one,[(k,s,cfg,devs,wk) for k in kinds for s in seeds]))
