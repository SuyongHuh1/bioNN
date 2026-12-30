import sys,os,json,ctypes as C,numpy as np
B=sys.argv[1]; sys.path.insert(0,B+'/bioF7Q3Slow'); os.chdir(B+'/bioF7Q3Slow')
from world import *
from concurrent.futures import ProcessPoolExecutor
P=C.c_void_p; I=C.c_int
DROP=('rho','rhow'); PUL=('lev','nu','nd','skew','c2c','verify'); OFF=('off','d2d'); THR=('spread','offs'); LEAK=('tau',)
def conds(mm):
    R=dict(mm.REAL); base={k:v for k,v in R.items() if k in('form','even','whole')}
    grp=dict(drop=DROP,pulse=PUL,off=OFF,thr=THR,leak=LEAK); o={'ideal':dict(base,rho=0,offs=0,spread=0),'real':dict(R)}
    for n,g in grp.items():
        o['-'+n]={k:v for k,v in R.items() if k not in g}
        for z in ('rho','offs','spread'): o['-'+n].setdefault(z,0)
        o['+'+n]=dict(o['ideal'],**{k:R[k] for k in g})
    o['rho']=dict(R,rhow=0); o['rhow']=dict(R,rho=1e-9)
    for r in (.01,.03,.1,.2,.25,.5,.75,1.5,2): o['drop*%g'%r]=dict(R,rho=R['rho']*r,rhow=R['rhow']*r)
    for n,d in (('EpiRAM','EpiRAM (SiGe)'),('FeFET','FeFET (HZO)')): o[n]=dict(base,**mm.dev(d,verify=3))
    return o
def run(j):
    s,A,K,G,c,ev,cond=j; cond,_,mode=cond.partition('@'); mode,_,sp=mode.partition('s'); late=float(mode[4:]) if mode.startswith('late') else 0; L5.sagmode(0 if mode=='noR' else 1,0 if mode=='noW' else 1); w=world(s,A=A,K=K,G=G,lived=c,news=0); kind=w['kind']; E1=w['e1']
    r=np.random.default_rng(s*101+7); _=r.integers(0,K,A); rule=r.integers(0,V,(K,G)); assert np.mean(w['Z']==rule[kind])>.9
    put5(.02,3,1,base=-late if late else 3); SET['broad'][2].update(span=float(sp or 12)); import mem as mm; kw=conds(mm)[cond]; kw["even"]=ev; m=Mem(A,G,s,**kw); p=m.m.m; last=np.full((A,G),-1); out=[]
    def look(tag):
        T=np.zeros((A,1600),np.float32); q=(I*64)(); f=(C.c_float*64)()
        for a in range(A):
            for z in range(L5.ties(p,a,q,f)): T[a,q[z]]=f[z]
        used=np.where(T.max(0)>0)[0]; Wd=np.full((len(used),G),-1); o=(I*(6*G))()
        for x,cc in enumerate(used):
            L5.says(p,int(cc),o)
            for g in range(G):
                if o[6*g]: Wd[x,g]=m.back.get((g,(o[6*g+1],o[6*g+2])),-1)
        Tu=T[:,used]; known=(Wd>=0).mean(1); mem=(Tu>0).sum(0)
        share=np.stack([np.bincount(kind,weights=Tu[:,x],minlength=K) for x in range(len(used))]); maj=share.argmax(1); pur=share.max(1)/share.sum(1)
        F=Tu>=.5; nk=np.stack([np.bincount(kind[F[:,x]],minlength=K) for x in range(len(used))]); big=nk.sum(1)>=8; kn_=((nk>=2)&(nk>=.1*nk.sum(1,keepdims=True))).sum(1); wt=nk.sum(1)*big
        KD=[float((wt*(kn_==i)).sum()/max(1,wt.sum())) for i in range(1,5)]+[float((wt*(kn_>=5)).sum()/max(1,wt.sum()))]
        good=(Wd==rule[maj])&(Wd>=0); wordok=good.sum(1)/np.maximum(1,(Wd>=0).sum(1))
        al=Tu@Tu.T; np.fill_diagonal(al,0); rho=[];num=[];epw=[];eta=[];Ns=[];rho0=[];own=[]
        U=np.argwhere(last<0); rr=np.random.default_rng(1); U=U[rr.permutation(len(U))[:1500]]; ok=0;ans=0;n=0
        exc=w['Z']!=rule[kind]
        for a,g in U:
            Y=rule[kind[a],g]
            if exc[a,g]: continue
            v,_=m.ask(int(a),int(g)); n+=1; ok+=v==Y; ans+=v is not None
            c_=al[a]*(last[:,g]>=0); N=c_.sum(); lived=last[:,g]>=0
            if N<=0: continue
            sm=kind==kind[a]; hit=last[:,g]==Y; d=np.where(hit,1.,-1/(V-1))
            rho.append((c_*sm).sum()/N); num.append((c_*d).sum()/N); Ns.append(N); rho0.append((sm&lived).sum()/max(1,lived.sum()))
            epw.append(((c_*sm*d).sum(),(c_*sm).sum())); eta.append(((c_*~sm*d).sum(),(c_*~sm).sum()))
        # growth table: by members
        bins=[(1,1),(2,2),(3,4),(5,8),(9,16),(17,32),(33,999)]; gr=[]
        for lo,hi in bins:
            z=(mem>=lo)&(mem<=hi)
            gr.append([int(z.sum())]+([float(known[z].mean()),float(wordok[z&(known>0)].mean()) if (z&(known>0)).any() else -1,float(pur[z].mean())] if z.any() else [-1,-1,-1]))
        ep=np.array(epw).sum(0) if epw else (0,1); et=np.array(eta).sum(0) if eta else (0,1)
        # per-question exact split
        kw=np.array([a/b if b>0 else np.nan for a,b in epw]); 
        v_=(C.c_double*16)(); L5.count(p,v_); per=np.bincount(maj[mem>=1],minlength=K); w_=(C.c_double*6)(); L5.sagw.argtypes=[P,P]; L5.sagw(p,w_); out.append(dict(sagw=list(w_),volt=v_[13],vmin=v_[14],lostw=v_[15],heard=v_[9],overlap=v_[10],split=float(per[np.bincount(kind,minlength=K)>0].mean()),KD=KD,tag=tag,ok=ok/n,ans=ans/n,cells=len(used),mem=float(mem.mean()),wmem=float((mem**2).sum()/mem.sum()),known=float((known*mem).sum()/mem.sum()),pur=float((pur*share.sum(1)).sum()/share.sum()),rho=float(np.mean(rho)),rho0=float(np.mean(rho0)),meas=float(np.mean(num)),kap=float(ep[0]/ep[1]),eta=float(et[0]/et[1]) if et[1] else 0,same=float(np.mean([a/N for (a,b),N in zip(epw,Ns)])),oth=float(np.mean([a/N for (a,b),N in zip(eta,Ns)])),raw=float(np.mean(np.where(last[last>=0]==rule[kind][last>=0],1.,-1/(V-1)))),grow=gr))
    done=0
    for frac in (.1,.4,1.):
        e=int(frac*len(E1)); m.live(E1[done:e],2)
        for a,g,v in E1[done:e]: last[a,g]=v
        done=e; look(frac)
    m.live([],20); look('rest'); return j,out
if __name__=='__main__':
    J=[(s,*x) for x in json.loads(sys.argv[3]) for s in range(int(sys.argv[4]),int(sys.argv[4])+int(sys.argv[5]))]
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        R=[]
        for x in ex.map(run,J): R.append(x); json.dump(R,open(sys.argv[2],'w'),default=float); print(x[0],flush=True)
