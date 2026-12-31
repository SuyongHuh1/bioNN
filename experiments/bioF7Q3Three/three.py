"""맥락 메모리의 세 조건(01-context-memory.md 1.2)을 여러 메모리에 똑같이 대 본다. 메모리 = 경험 목록과 물음(단서, 맥락)을 받아 답 넷의 증거 E를 내는 것.
python3 three.py cond 첫시드 짜임수 되풀이 | use 첫시드 배움 시험"""
import sys, os; from pathlib import Path; Z=Path(__file__).resolve().parent; ARG=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=[str(Z.parent/'bioF7Q3Pulse'),str(Z.parent/'bioF7Q3Map')]
from pulse import *; from versus import Map; import random, statistics as st; B0=.5      # 셈한 표는 log(수 + .5)로 넘긴다
def last(W): B=np.full((W['A'],W['G']),-1); [B.__setitem__((a,g),v) for a,g,v in W['e1']+W['e2']]; return B
def table(W, w):      # w(B,a,g): 단서마다의 무게
    B=last(W); out=[]
    for a,g,_ in W['Q']: x=w(B,a,g); e=np.zeros(V); [e.__setitem__(B[b,g],e[B[b,g]]+x[b]) for b in range(len(B)) if B[b,g]>=0]; out.append(np.log(e+B0))
    return np.array(out)
def alike(B,a,g): k=(B[a]>=0)&(B>=0); k[:,g]=False; n=k.sum(1); z=np.maximum(0,(((B==B[a])&k).sum(1)-n/V)/np.sqrt(n+3)); z[a]=3; return z
def even(B,a,g): k=(B[a]>=0)&(B>=0); k[:,g]=False; w=(k.sum(1)%2==0)*1.; w[a]=1; return w
def names(B,a,g,kind=None): X=np.random.default_rng(77).normal(size=(len(B),32)); X=X if kind is None else X*.5+np.random.default_rng(78).normal(size=(99,32))[kind]; X/=np.linalg.norm(X,axis=1,keepdims=True); return np.exp(4*(X@X[a]-1))*4      # 이름의 벡터는 경험과 무관
def cmap(W, s, eta=.01, ep=10):
    m=Map(s,W['A'],W['G'],V,64,eta); E=W['e1']+W['e2']; n=-(-len(E)//8); buf={}
    for i in range(0,len(E),n): buf.update({(a,g):v for a,g,v in E[i:i+n]}); m.fit([(*k,v) for k,v in buf.items()],ep)
    return np.array([[-((m.Q[a]+m.U[g]-m.Q[W['A']+g*V+v])**2).sum() for v in range(V)] for a,g,_ in W['Q']])
def circuit(W, s, **k): W=dict(W,s=s); return pulses(W,live(W,fair=1,rest=20,**k))[:,:,0]
MEM={'그 칸의 표':lambda W,s:table(W,lambda B,a,g:np.eye(len(B))[a]),'맥락의 다수결':lambda W,s:table(W,lambda B,a,g:np.ones(len(B))),'이름으로 검색':lambda W,s:table(W,names),'이름이 종류를 앎':lambda W,s:table(W,lambda B,a,g:names(B,a,g,W.get('kind',np.arange(len(B))%2))),'짝수면 베낌':lambda W,s:table(W,even),'경험이 닮은 단서 검색':lambda W,s:table(W,alike),'인지 지도':cmap,'Q3 회로':circuit,'Q3 회로, AlOx':lambda W,s:circuit(W,s,**mem.REAL)}
LUCK=('인지 지도','Q3 회로','Q3 회로, AlOx')      # 안에 무작위가 있어 E를 평균으로 봄
def pair(c, n, hit, u2=False, drop=False):      # 단서 a, b가 맥락 n개를 함께 겪고 b만 g=n에서 u를 겪음
    r=np.random.default_rng(c*7+n); x=r.integers(0,V,n); off=r.integers(1,V,n); o=r.permutation(n); u=int(r.integers(V)); alt=int((u+r.integers(1,V))%V); ok=set(o[:hit].tolist()); e=[(0,q,int(x[q])) for q in range(n)]+[(1,q,int(x[q] if q in ok else (x[q]+off[q])%V)) for q in range(n)]+[(1,n,alt if u2 else u)]; e=[k for k in e if not (drop and k[:2]==(1,0))]; e=[k for k in e for _ in range(3)]; i=random.Random(c).sample(range(len(e)),len(e)); return dict(A=2,G=n+1,s=c,e1=[e[j] for j in i],e2=[],Q=[(0,n,'')]),u,alt
def one(j):
    k,c,n,rep=j; f=MEM[k]; S=range(rep if k in LUCK else 1); up=[]
    for h in range(n+1): W,u,alt=pair(c,n,h); up.append([f(W,c*1000+s)[0] for s in S])
    flip=[[f(pair(c,n,h,True)[0],c*1000+s)[0] for s in S] for h in (0,n)]; less=[np.array([f(pair(c,n,n,x,True)[0],c*1000+s)[0] for s in S]) for x in (False,True)]; up=np.array(up); flip=np.array(flip); oth=[v for v in range(V) if v!=u]
    pull=up[:,:,[u]]-up[:,:,oth]; move=lambda A,B:(A[:,u]-A[:,alt])-(B[:,u]-B[:,alt]); return dict(n=n,pull=pull,all=move(up[n],flip[1]),none=move(up[0],flip[0]),less=move(*less))
def cond(lo, N, rep):
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for k in MEM:
            R=list(ex.map(one,[(k,lo+c,(4,8,12)[c%3],rep) for c in range(N)],chunksize=2)); A=np.array([x['all'].mean() for x in R]); D=np.array([x['none'].mean() for x in R]); F=np.array([x['less'].mean() for x in R]); size=max(abs(A).max(),1e-9); z=lambda x:x.mean()/(x.std(ddof=1)/len(x)**.5+1e-12); bad=tot=0; big=[]; M=sum(x['n']*3 for x in R)
            for x in R:
                d=np.diff(x['pull'],axis=0); big.append((x['pull'][-1]-x['pull'][0]).mean())
                for h in range(len(d)):
                    for v in range(3): tot+=1; q=d[h,:,v]; bad+=(q.mean()<-1e-9) if len(q)==1 else (z(q)<-4.5 and q.mean()<-.01*size)
            big=np.array(big); c1=abs(A).max()>1e-9 and (k not in LUCK or z(A)>4); c2=any(abs(abs(A)-abs(y)).max()>1e-9 and (k not in LUCK or abs(z(abs(A)-abs(y)))>4) for y in (D,F)); c3=bad==0 and big.max()>1e-9 and (k not in LUCK or z(big)>4)
            at=[np.mean([x['pull'][round(q*x['n'])].mean() for x in R]) for q in (0,.25,.5,.75,1)]; print(f"{k:14s} 1:{'○' if c1 else '×'} 2:{'○' if c2 else '×'} 3:{'○' if c3 else '×'} | b의 답을 바꿀 때 움직임: 모두 맞음 {A.mean():.2f}, 모두 어긋남 {D.mean():.2f}, 기록 하나 적음 {F.mean():.2f} | 맞은 비율 0~1의 끌림 {' '.join(f'{q:.2f}' for q in at)} | 거꾸로 {bad}/{tot}",flush=True)
def life3(j): s,k=j; W=world(s,news=0,exc=0); return dict(y=W['y'],c=np.array(W['c']).astype(str),S=senses(W),E=MEM[k](W,s))
def use(lo, a, b):
    ya=np.random.default_rng(5).integers(0,V,6000); ai=MLPClassifier((48,),max_iter=60,random_state=0).fit(senses(dict(s=10**7,y=ya)),ya)
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for k in MEM:
            R=list(ex.map(life3,[(lo+i,k) for i in range(a+b)])); L=[np.log(ai.predict_proba(d['S'])+1e-6) for d in R]; w=plus(np.concatenate(L[:a]),np.concatenate([d['E'] for d in R[:a]])[:,:,None],np.concatenate([d['y'] for d in R[:a]])); f=lambda X,d,t:100*np.mean([(x==x.max())[y]/(x==x.max()).sum() for x,y,c in zip(X,d['y'],d['c']) if c==t]); T={}
            for t in ('겪음','안 겪음'): T[t]=[[f(d['E'],d,t),f(l,d,t),f(l*w[0]+d['E']*w[1],d,t)] for l,d in zip(L[a:],R[a:])]
            print(f'{k:14s}',' | '.join(f"{t}: 메모리만 {np.mean(x,0)[0]:.1f}, AI만 {np.mean(x,0)[1]:.1f}, AI+메모리 {np.mean(x,0)[2]:.1f} (이득 {ci_([q[2]-q[1] for q in x])})" for t,x in T.items()),flush=True)
def tune(j): R=[(W,cmap(W,0,*j)) for W in (world(1430300+i,news=0,exc=0) for i in range(6))]; return np.mean([(E.argmax(1)==W['y'])[W['c']=='안 겪음'].mean() for W,E in R]),j
def ci_(x): x=np.array(x); b=np.random.default_rng(0).choice(x,(4000,len(x))).mean(1); return f'{x.mean():+.1f} [{np.quantile(b,.025):+.1f}, {np.quantile(b,.975):+.1f}]'
if __name__=='__main__': 
    if ARG[0]=='tune':
        with ProcessPoolExecutor(2) as ex: print(sorted(ex.map(tune,[(e,p) for e in (.003,.01,.03,.1) for p in (3,10,30,100)]),reverse=True)[:5])
    else: {'cond':cond,'use':use}[ARG[0]](*map(int,ARG[1:]))
