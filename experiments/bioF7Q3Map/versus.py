"""회로와 인지 지도(Wang 외 2026의 규칙)를 같은 삶에서 견준다. 경험은 토막으로 오고 토막마다 쉰다(회로와 같음). 바뀐 때는 누구에게도 알리지 않는다.
상대 둘. 저장: 칸마다 마지막 경험을 저장하고, 앞의 기록과 어긋나는 맥락을 알아채 어긋난 단서와 닮은 단서들의 옛 기록을 버리고, 쉴 때 되풀이해 배우고, 틀리는 칸은 예외 목록에. 흐름: 저장 없이 오는 대로만 배우고 예외 목록은 있음.
python3 versus.py tune | dev | confirm 시드"""
import sys, os, random, statistics as st, numpy as np; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
Z=Path(__file__).resolve().parent; ARG=sys.argv[1:]
WORLD={'작음':(32,8,2,2,1,.5,0,1),'무리 4':(512,16,4,4,4,.2,.05,1),'무리 16':(512,16,16,4,4,.2,.05,1),'절반만 바뀜':(512,16,4,4,4,.2,.05,.5)}      # 단서 맥락 무리 값 바뀐맥락 들은몫 예외 바뀌는무리의몫
NAME=('들음','옛것만 겪음','한 번도 안 겪음','안 바뀐 칸','예외','같은 맥락의 안 바뀐 무리')
def world(s,A,G,K,V,ch,heard,exc,part):
    r=random.Random(s*17+3)
    while True:
        R=[[r.randrange(V) for _ in range(G)] for _ in range(K)]
        if min(sum(x!=y for x,y in zip(R[p],R[q])) for p in range(K) for q in range(p))>=G/2: break
    kind=[i%K for i in range(A)]; r.shuffle(kind); P=[(a,g) for a in range(A) for g in range(G)]; r.shuffle(P); old=set(P[:round(.6*len(P))]); odd={p:(R[kind[p[0]]][p[1]]+r.randrange(1,V))%V for p in sorted(old) if r.random()<exc}; e1=[(a,g,odd.get((a,g),R[kind[a]][g])) for a,g in sorted(old) for _ in range(3)]; r.shuffle(e1)
    C=r.sample(range(G),ch); R2=[list(x) for x in R]; mv={(k,g) for g in C for k in r.sample(range(K),round(part*K))}
    for k,g in mv: R2[k][g]=(R[k][g]+r.randrange(1,V))%V
    H={(a,g) for a in range(A) for g in C if (kind[a],g) in mv and r.random()<heard}; e2=[(a,g,R2[kind[a]][g]) for a,g in sorted(H) for _ in range(3)]; r.shuffle(e2); m=lambda a,g:(kind[a],g) in mv
    Q={'들음':list(H),'옛것만 겪음':[p for p in old if m(*p) and p not in H and p not in odd],'한 번도 안 겪음':[p for p in P if m(*p) and p not in old and p not in H],'안 바뀐 칸':[p for p in old if p[1] not in C and p not in odd],'예외':[p for p in odd if p[1] not in C],'같은 맥락의 안 바뀐 무리':[p for p in old if p[1] in C and not m(*p) and p not in odd]}
    return e1,e2,Q,lambda n,a,g: odd[a,g] if n=='예외' else R2[kind[a]][g]
def score(ask,Q,true): return {n:100*st.mean(ask(a,g)==true(n,a,g) for a,g in X) for n,X in Q.items() if X}
def cut(E,n): k=-(-len(E)//n); return [E[i:i+k] for i in range(0,len(E),k)]
class Map:
    def __init__(s,seed,A,G,V,D,eta): r=s.r=np.random.default_rng(seed); s.A,s.G,s.V,s.eta=A,G,V,eta; s.Q=r.normal(size=(A+G*V,D)); s.U=.1*r.normal(size=(2*G,D)); s.book={}; s.buf={}
    def fit(s,E,ep,b=16):
        E=np.array(E); o=s.A+E[:,1]*s.V+E[:,2]; F=np.concatenate([np.c_[E[:,0],E[:,1],o],np.c_[o,s.G+E[:,1],E[:,0]]])
        for _ in range(ep):
            for i in np.array_split(s.r.permutation(len(F)),max(1,len(F)//b)): x,a,n=F[i].T; e=s.Q[n]-s.Q[x]-s.U[a]; np.add.at(s.Q,n,-s.eta*e); np.add.at(s.U,a,s.eta*e)      # 논문의 식 3, 4
    def guess(s,a,g): b=s.A+g*s.V; return int(np.argmin(((s.Q[a]+s.U[g]-s.Q[b:b+s.V])**2).sum(1)))
    def ask(s,a,g): return s.book[a,g] if (a,g) in s.book else s.guess(a,g)
    def stored(s,E,ep):      # 토막 하나 + 쉼
        new={(a,g):v for a,g,v in E}; again={}; [again.setdefault(g,[]).append(s.buf[a,g]!=v) for (a,g),v in new.items() if (a,g) in s.buf]
        W=None
        for g,x in again.items():
            if sum(x)>=2 and st.mean(x)>=.5:      # 이 맥락이 바뀌었다. 어긋난 단서와 다른 맥락들에서 답이 닮은(8할) 단서의 옛 기록만 버린다
                W=np.array([[s.guess(a,h) for h in range(s.G)] for a in range(s.A)]) if W is None else W; o=[h for h in range(s.G) if h!=g]; c=W[[a for (a,h),v in new.items() if h==g and s.buf.get((a,g),v)!=v]][:,o]; near=((W[:,None,o]==c[None]).mean(2)>=.8).any(1)|s.all; s.buf={k:v for k,v in s.buf.items() if k[1]!=g or not near[k[0]]}
        s.buf.update(new); s.fit([(*k,v) for k,v in s.buf.items()],ep); s.book={k:v for k,v in s.buf.items() if s.guess(*k)!=v}
    def flow(s,E,ep):      # 저장 없음. 토막 안의 경험을 온 차례로 ep번씩 고치고, 틀린 채 남은 것만 목록에
        for e in E:
            s.fit([e]*1,ep,1); k=e[:2]
            if s.guess(*k)!=e[2]: s.book[k]=e[2]
            else: s.book.pop(k,None)
        s.book={k:v for k,v in s.book.items() if s.guess(*k)!=v}
def rival(j):
    s,w,kind,(D,eta,ep,*o)=j; W=WORLD[w]; e1,e2,Q,true=world(s,*W); m=Map(s,W[0],W[1],W[3],D,eta); m.all=bool(o)
    for E in cut(e1,8)+cut(e2,2): getattr(m,kind)(E,ep)
    return score(m.ask,Q,true)|{'적은 것':len(m.buf)+len(m.book)}
def ours(j):
    global N
    if 'N' not in globals():
        os.chdir(Z.parent/'bioF7Q3Audit'); sys.path.insert(0,'.'); a=sys.argv; sys.argv=['q','x','0','1']; N={'__name__':'x','__file__':str(Z.parent/'bioF7Q3Audit'/'audit.py')}; exec(open('audit.py').read().split("if __name__=='__main__':\n    S=")[0],N); sys.argv=a; N['DV']['Knowm']=dict(form=1,even=2,whole=1)|N['broad'].dev('Knowm W (PCB)',verify=3,**N['Q'])
    s,w,d=j; W=WORLD[w]; e1,e2,Q,true=world(s,*W); N['circuit'](); N['L'].aud(0,0,0,0); import mem; m=mem.Mem(W[0],W[1],s,**N['DV'][d]); N['SET']['broad']=(N['L'],*N['SET']['broad'][1:]); m.live(e1,8); m.live([],2); m.live(e2,2); m.live([],8); return score(lambda a,g:m.ask(a,g)[0],Q,true)
def mean(r): return st.mean(r[n] for n in NAME if n in r)
def ci(x): x=np.array(x); b=np.random.default_rng(0).choice(x,(5000,len(x))).mean(1); return f'{x.mean():+.1f} [{np.quantile(b,.025):+.1f}, {np.quantile(b,.975):+.1f}]'
def show(R): return f'평균 {st.mean(map(mean,R)):.1f} | '+' | '.join(f'{n} {st.mean(r[n] for r in R if n in r):.1f}' for n in (*NAME,'적은 것') if any(n in r for r in R))
if __name__=='__main__':
    ex=ProcessPoolExecutor(2)
    if ARG[0]=='tune':
        for w in ARG[1:] or WORLD:
            for k,H in ((('stored',[(64,e,p) for e in (.003,.01,.03) for p in (10,30)]),('flow',[(64,e,p) for e in (.003,.01,.03,.1,.3) for p in (1,3)]))[:1 if os.environ.get('ONE') else 2]):
                X=list(ex.map(rival,[(1430100+s,w,k,h) for h in H for s in range(2)])); m=[st.mean(map(mean,X[2*i:2*i+2])) for i in range(len(H))]; i=int(np.argmax(m)); print(w,k,H[i],show(X[2*i:2*i+2]),flush=True)
    if ARG[0]=='ours':
        for w in WORLD: print(w,'회로',show(list(ex.map(ours,[(1430100+s,w,ARG[1]) for s in range(6 if WORLD[w][0]>99 else 12)]))),flush=True)
    if ARG[0]=='confirm':
        BEST={'작음':((64,.01,10),(64,.1,3)),'무리 4':((64,.01,10),(64,.1,1)),'무리 16':((64,.01,10,'통째'),(64,.003,1)),'절반만 바뀜':((64,.003,30),(64,.1,1))}; s0=int(ARG[1]); ok={1:[],2:[],3:[],4:[]}
        for w,(a,b) in BEST.items():
            S=range(s0,s0+(40 if w=='작음' else 12)); R={'회로':list(ex.map(ours,[(s,w,'이상적') for s in S])),'회로 Knowm':list(ex.map(ours,[(s,w,'Knowm') for s in S])),'저장하는 상대':list(ex.map(rival,[(s,w,'stored',a) for s in S])),'흐름만 상대':list(ex.map(rival,[(s,w,'flow',b) for s in S]))}; print(f'== {w} (시드 {len(S)})')
            for k,r in R.items(): print('  ',k,show(r))
            d={k:np.array(list(map(mean,R['회로'])))-np.array(list(map(mean,R[k]))) for k in R if k!='회로'}; print('   회로 빼기:',' | '.join(f'{k} {ci(x)}' for k,x in d.items()),flush=True); lo=lambda x:float(ci(x).split('[')[1].split(',')[0])
            if w!='작음': ok[1].append(lo(d['흐름만 상대'])>0)
            ok[2].append(lo(d['저장하는 상대'])>-5); ok[3].append(min(st.mean(r[n] for r in R['회로']) for n in ('안 바뀐 칸','예외') if n in R['회로'][0])>=95); ok[4].append(d['회로 Knowm'].mean()<=5)
        print({1:all(ok[1]),2:sum(ok[2])>=3,3:all(ok[3]),4:all(ok[4])},ok)
