"""실제 자료에서 겨룬다. python3 contest.py dev 수 (상대의 설정만 고른다) | confirm 첫나누기 수"""
import sys,json; from pathlib import Path; H_=Path(__file__).resolve().parent; sys.path[:0]=[str(H_.parent/'bioF7Q3Shock')]
ARGS=sys.argv[1:]; import confirm as cf; from confirm import Join,DEV,DF,B,NEW,pool,np,V; import tables as tb; ci_=cf.ci_; DS=[d for d in DEV if d[:5] in ('FeFET','AlOx/','EpiRA')]
def counts(W,old=1.):      # 둘째 때의 기록에 견준 첫째 때 기록의 무게
    N=np.zeros((W['A'],W['G'],V)); [N.__setitem__((a,g,v),N[a,g,v]+1) for a,g,v in W['e1']]; N*=old; [N.__setitem__((a,g,v),N[a,g,v]+1) for a,g,v in W['e2']]; return N
def mode(W,old): return np.broadcast_to(counts(W,old).sum(0).argmax(1),(W['A'],W['G']))
def alike(N): K=(N.sum(2)>0); O=np.eye(V)[N.argmax(2)]*K[:,:,None]; k=K.astype(float); n=k@k.T; s=np.einsum('agv,bgv->ab',O,O); q=np.array([(O[:,g].sum(0)/max(1,k[:,g].sum()))for g in range(O.shape[1])]); c=k@((q**2).sum(1)[:,None]*k.T); z=(s-c)/np.sqrt(n+3); np.fill_diagonal(z,-9); return z,O,K      # 우연히 맞을 몫은 상황마다 잰다
def search(W,top,p,old):
    N=counts(W,old); z,O,K=alike(N); F=N/np.maximum(N.sum(2,keepdims=True),1e-9); base=N.sum(0)/np.maximum(N.sum((0,2))[:,None],1e-9); P=np.zeros((W['A'],W['G']),int)
    for g in range(W['G']):
        w=np.where(K[:,g],np.maximum(z,0)**p,0)
        if top: w=np.where(w>=-np.sort(-w,1)[:,[top-1]],w,0)
        P[:,g]=(w@F[:,g]+1e-3*base[g]).argmax(1)
    return P
def factor(W,lam,r,old,it=300):
    A,G=W['A'],W['G']; rg=np.random.default_rng(1); N=counts(W,old); n=N.sum(2,keepdims=True); P=[.3*rg.standard_normal((A,r)),.3*rg.standard_normal((G*V,r)),np.zeros((G*V,1))]; m=[0*p for p in P]; q=[0*p for p in P]
    for t in range(1,it+1):
        x=(P[0]@P[1].T+P[2].T).reshape(A,G,V); p=np.exp(x-x.max(2,keepdims=True)); p/=p.sum(2,keepdims=True); e=(n*p-N).reshape(A,-1); g=[e@P[1]+lam*P[0],e.T@P[0]+lam*P[1],e.sum(0)[:,None]+.1*P[2]]
        for i in range(3): m[i]=.9*m[i]+.1*g[i]; q[i]=.999*q[i]+.001*g[i]**2; P[i]-=.03*m[i]/(1-.9**t)/(np.sqrt(q[i]/(1-.999**t))+1e-8)
    return (P[0]@P[1].T+P[2].T).reshape(A,G,V).argmax(2)
def own(W):      # 제 칸의 마지막 기록
    Y=np.full((W['A'],W['G']),-1); [Y.__setitem__((a,g),v) for a,g,v in W['e1']+W['e2']]; return Y
def onebit(W,S,top=10):      # 마지막 답에 '동의받았나' 1비트를 붙인 표. 동료는 표가 스스로 찾는다. 동의받은 것은 소식을 들은 동료들의 새 답을 따른다
    X=dict(W,e2=[]); N=counts(X); z,O,K=alike(N); Y=own(W); R=S.copy(); N2=counts(dict(W,e1=[])); K2=N2.sum(2)>0; O2=np.eye(V)[N2.argmax(2)]*K2[:,:,None]
    for g in range(W['G']):
        for a in np.where(Y[:,g]>=0)[0]:
            R[a,g]=Y[a,g]
            if K2[a,g]: continue
            b=np.argsort(-np.where(K[:,g],z[a],-9))[:top]; agree=O[b,g].sum(0).argmax()==Y[a,g]; h=np.argsort(-np.where(K2[:,g],z[a],-9))[:top]; h=h[K2[h,g]]
            if agree and len(h): R[a,g]=O2[h,g].sum(0).argmax()
    return R
def score(W,P):
    ok=P==W['Z']; c=W['cat']; o={'안 겪음':100*ok[c==1].mean()}
    if W['e2']: d=W['X']!=W['Z']; u=c==0; o.update({'겪은 뒤 소식 없음':100*ok[u].mean(),'그중 바뀐 것':100*ok[u&d].mean(),'그중 그대로인 것':100*ok[u&~d].mean()})
    else: o['겪음']=100*ok[c==0].mean()
    return o
T=tb.load(); OLDS=lambda n:(1,.25,.05) if n=='nations' else (1,)
def dev(j):
    n,s=j; W=tb.world(T,n,s); sc=lambda P:np.mean([score(W,P)[k] for k in (('안 겪음','겪은 뒤 소식 없음') if n=='nations' else ('안 겪음',))]); return n,{'mode':[(str([o]),sc(mode(W,o))) for o in OLDS(n)],'search':[(str([t,p,o]),sc(search(W,t,p,o))) for t in (5,20,60,0) for p in (1,3) for o in OLDS(n)],'factor':[(str([l,r,o]),sc(factor(W,l,r,o))) for l in (1,3,8,20) for r in (8,32) for o in OLDS(n)]}
def mine(W,s,d,k): m=Join(W['A'],W['G'],s+1,d,**k).live(W['e1'],8).live([],20); return (m.live(W['e2'],2).live([],4) if W['e2'] else m).out()
def conf(j):
    n,s=j; W=tb.world(T,n,s); c={k:json.loads(v) for k,v in BEST[n].items()}; o={'가장 흔한 답':score(W,mode(W,*c['mode']))}; S=search(W,*c['search']); o['검색']=score(W,S); o['행렬 분해']=score(W,factor(W,*c['factor'])); Y=own(W); o['제 기록 표']=score(W,np.where(Y>=0,Y,mode(W,*c['mode']))); 
    if W['e2']: o['1비트 표']=score(W,onebit(W,S))
    o['앞 규칙, FeFET']=score(W,mine(W,s,DF,B)); o.update({'새 규칙, '+d[:6].strip('/ '):score(W,mine(W,s,d,NEW)) for d in DS}); return n,o
if __name__=='__main__':
    if ARGS[0]=='dev':
        R=pool(dev,[(n,s) for n in T for s in range(int(ARGS[1]))]); best={}
        for n in T:
            M=[o for k,o in R if k==n]; best[n]={}
            for q in M[0]: x=np.mean([[v for _,v in o[q]] for o in M],0); i=int(x.argmax()); best[n][q]=M[0][q][i][0]; print(tb.NAME[n],q,best[n][q],f'{x[i]:.1f} (가장 낮은 설정 {x.min():.1f})',flush=True)
        json.dump(best,open(H_/'best.json','w'))
    else:
        lo,k=int(ARGS[1]),int(ARGS[2]); R=pool(conf,[(n,lo+i) for n in T for i in range(k)])
        for n in T:
            M=[o for q,o in R if q==n]; print(f'\n== {tb.NAME[n]}'); ks=list(M[0]['검색']); print(' '*14+' | '.join(ks)); g=lambda m,q: np.array([o[m][q] for o in M])
            for m in M[0]: print(f'{m:14s} '+' | '.join(f'{g(m,q).mean():.1f}' for q in ks))
            for m in ('가장 흔한 답','검색','행렬 분해','제 기록 표','1비트 표','앞 규칙, FeFET'):
                if m in M[0]: print(f'  새 규칙(FeFET) − {m}: '+' | '.join(f'{q} {ci_(g("새 규칙, FeFET",q)-g(m,q))}' for q in ks))
try: BEST=json.load(open(H_/'best.json'))
except OSError: BEST=None
