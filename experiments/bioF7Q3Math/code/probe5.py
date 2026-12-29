
import sys,os,json,ctypes as C,numpy as np
B=sys.argv[1]; sys.path.insert(0,B+'/bioF7Q3Slow'); os.chdir(B+'/bioF7Q3Slow')
from world import *
from concurrent.futures import ProcessPoolExecutor
P=C.c_void_p; I=C.c_int
L5.plant_event.argtypes=[P,I,I,I]; L5.plant.argtypes=[P,I,I,I]; L5.plant_tie.argtypes=[P,I,I]; L5.who.argtypes=[P,I,I,C.c_void_p]
def run(j):
    s,A,K,mode,nights,G_,ev=j; w=world(s,A=A,K=K,news=0,G=G_); G=w['G']; kind=w['kind']; Z=w['Z']; E1=w['e1']
    r=np.random.default_rng(s*101+7); _=r.integers(0,K,A); rule=r.integers(0,V,(K,G))
    put5(.02,3,1); m=Mem(A,G,s,even=ev); p=m.m.m
    if mode=='pure':
        spots=[(4*(x//1)+3)*40+(4*y+3) for x in range(9) for y in range(9)][:K]
        for k in range(K):
            for g in range(G): b,y=m.sym(g,int(rule[k,g])); L5.plant(p,spots[k],2*g,L5.plant_event(p,0,b,y))
        for a in range(A): L5.plant_tie(p,a,spots[kind[a]])
    last=np.full((A,G),-1)
    for a,g,v in E1: last[a,g]=v
    ph=np.stack([(last==v).sum(0)/np.maximum(1,(last>=0).sum(0)) for v in range(V)],1)
    exc=Z!=rule[kind]
    def look():
        T=np.zeros((A,1600),np.float32); q=(I*64)(); f=(C.c_float*64)()
        for a in range(A):
            for z in range(L5.ties(p,a,q,f)): T[a,q[z]]=f[z]
        used=np.where(T.max(0)>0)[0]; Wd=np.full((1600,G),-1); o=(I*(6*G))()
        for c in used:
            L5.says(p,int(c),o)
            for g in range(G):
                if o[6*g]: Wd[c,g]=m.back.get((g,(o[6*g+1],o[6*g+2])),-1)
        F=0; Tu=T[:,used]; Wu=Wd[used]
        kn=(last[:,None,:]>=0)&(Wu[None]>=0); ag=kn&(last[:,None,:]==Wu[None]); px=np.take_along_axis(ph[None].repeat(A,0),np.maximum(last,0)[:,:,None],2)[:,:,0]
        S=(2*(ag-px[:,None,:]*kn)-(kn&~ag)).sum(2); F=float((Tu*S).sum())/A; pos=float((S[Tu>.5]>0).mean()) if (Tu>.5).any() else 0
        maj=np.array([np.bincount(kind,weights=T[:,c],minlength=K).argmax() if T[:,c].any() else -1 for c in range(1600)])
        pur=float(np.mean([Tu[:,j][kind==maj[c]].sum()/Tu[:,j].sum() for j,c in enumerate(used)])) if len(used) else 0
        wpur=float(sum(Tu[:,j][kind==maj[c]].sum() for j,c in enumerate(used))/max(1e-9,Tu.sum()))
        best=np.where(Tu>.05,Tu*S,-99); bi=best.argmax(1); F1=float(np.maximum(0,best.max(1)).mean()); mk=maj[used]; right=(mk[None]==kind[:,None]); firm=Tu>.5; ex=firm.copy(); ex[np.arange(A),bi]=False; tc=float(firm.sum(1).mean()); br=float(right[np.arange(A),bi].mean()); er=float(right[ex].mean()) if ex.any() else -1; nx=float(ex.sum(1).mean()); wrongbest=float(((S*(firm))[~right&firm]).mean()) if (~right&firm).any() else 0
        ov=kn.sum(2); wr=(~right)&firm; planted=np.isin(used,spots) if mode=='pure' else np.zeros(len(used),bool); full_=(Wu>=0).sum(1); hs=lambda M:[float(np.percentile(ov[M],q)) for q in (10,50,90)] if M.any() else []; wn=np.where(wr); OV=dict(wrong_ov=hs(wr),right_ov=hs(right&firm),nwrong=int(wr.sum()),nright=int((right&firm).sum()),wrong_in_planted=int((wr&planted[None]).sum()),nplanted=int(planted.sum()),words_new=[float(np.percentile(full_[~planted],q)) for q in (10,50,90)] if (~planted).any() else [],wS_pl=int((wr&planted[None]&(S>0)).sum()),cand_pl=int(((S>0)&planted[None]&~right).sum()),ov_pl=float(ov[:,planted].mean()))
        cnt=dict(ok=0,blank=0,cell=0,word=0,n=0,ans=0); e=(I*1)()
        rr=np.random.default_rng(1); U=np.argwhere((last<0)&~exc); U=U[rr.permutation(len(U))[:600]]
        for a,g in U:
            c=L5.who(p,int(a),int(2*g),e); cnt['n']+=1; t=rule[kind[a],g]; v,_l=m.ask(int(a),int(g)); cnt['ans']+=v==t
            if c<0: cnt['blank']+=1
            elif Wd[c,g]==t: cnt['ok']+=1
            elif maj[c]!=kind[a]: cnt['cell']+=1
            else: cnt['word']+=1
        return dict(OV=OV,F1=F1,ties=tc,bestright=br,extraright=er,extra=nx,F=F,pos=pos,purity=wpur,cells=len(used),**{k:v/max(1,cnt['n']) for k,v in cnt.items() if k!='n'})
    out=[]; m.live(E1,8); out.append((0,look()))
    t=0
    for n in range(1,nights+1):
        m.live([],1)
        if n in (20,60,100): out.append((n,look()))
    return j,out
if __name__=='__main__':
    lo,n=int(sys.argv[3]),int(sys.argv[4]); C_=[(16,2),(32,2),(64,2),(16,1)] if len(sys.argv)<6 else [tuple(map(int,sys.argv[5].split(',')))]; J=[(s,1536,48,'pure',int(os.environ.get('NI',100)),g,e) for s in range(lo,lo+n) for g,e in C_]
    pass 
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        R=[]
        for x in ex.map(run,J):
            R.append(x); json.dump(R,open(sys.argv[2],'w'),default=float); print(x[0],len(R),flush=True)
