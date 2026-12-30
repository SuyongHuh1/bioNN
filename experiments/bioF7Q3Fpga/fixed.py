"""소식 퍼지기: 맥락 몇의 뜻이 무리마다 바뀌고 일부 단서만 새것을 겪는다. 나머지에게 묻는다. python3 news.py 시드 개수"""
import sys; lo_,n_=int(sys.argv[1]),int(sys.argv[2]); mode=sys.argv[3]; sys.argv=['q','x','0','1']
exec(open('../bioF7Q3Audit/audit.py').read().split("if __name__=='__main__':\n    S=")[0])
L=C.CDLL(str(Path('libfixed.so').resolve())); L.aud.argtypes=[C.c_float,C.c_float,C.c_float,C.c_int]
for f in ('make','gone','night','step','rd','count','map_','ties'): getattr(L,f).argtypes=getattr(broad.M_,f).argtypes
L.make.restype=C.c_void_p
DV['Knowm']=dict(form=1,even=2,whole=1)|broad.dev('Knowm W (PCB)',verify=3,**Q)
class Fresh(TimeTable):
    """고친 표에 하나 더: 닮은 단서들의 가장 최근 기록 다섯이 모두 내 기록보다 새것이고 넷 넘게 한목소리면 그쪽을 따른다."""
    def ask(s,a,g):
        S=s.sim(a); m=s.t.get((a,g),-1); z=sorted((x for x in S if g in s.by[x]),key=lambda x:-s.t[x,g])[:5]
        if len(z)>=3 and s.t[z[-1],g]>m:
            e,n=Counter(s.by[x][g][0] for x in z).most_common(1)[0]
            if n>=.8*len(z): return e
        return TimeTable.ask(s,a,g)
def go(j):
    s,A,G,K,V,d,ch,heard,exc=j; circuit(); L.aud(0,0,0,TG); L.fx(*FX); import mem; r=random.Random(s*17+3)
    while True:
        R=[[r.randrange(V) for _ in range(G)] for _ in range(K)]
        if min(sum(x!=y for x,y in zip(R[p],R[q])) for p in range(K) for q in range(p))>=G/2: break
    kind=[i%K for i in range(A)]; P=[(a,g) for a in range(A) for g in range(G)]; r.shuffle(P); old=set(P[:round(.6*len(P))]); odd={p:(R[kind[p[0]]][p[1]]+r.randrange(1,V))%V for p in sorted(old) if r.random()<exc}; e1=[(a,g,odd.get((a,g),R[kind[a]][g])) for a,g in sorted(old) for _ in range(3)]; r.shuffle(e1)
    C_=r.sample(range(G),ch); R2=[list(x) for x in R]
    for k in range(K):
        for g in C_: R2[k][g]=(R[k][g]+r.randrange(1,V))%V
    H_={(a,g) for a in range(A) for g in C_ if r.random()<heard}; e2=[(a,g,R2[kind[a]][g]) for a,g in sorted(H_) for _ in range(3)]; r.shuffle(e2)
    m=mem.Mem(A,G,s,side=SIDE,up=UP,**DV[d]); SET['broad']=(L,*SET['broad'][1:]); m.live(e1,8); m.live([],2); m.live(e2,2); m.live([],8); T=TimeTable(e1+e2); F=Fresh(e1+e2)
    sets={'들음':[p for p in H_],'옛것만 겪음':[(a,g) for a,g in old if g in C_ and (a,g) not in H_ and (a,g) not in odd],'한 번도 안 겪음':[(a,g) for a in range(A) for g in C_ if (a,g) not in old and (a,g) not in H_],'안 바뀐 칸':[(a,g) for a,g in old if g not in C_ and (a,g) not in odd],'예외':[(a,g) for a,g in odd if g not in C_]}
    ans={'회로':lambda a,g:m.ask(a,g)[0],'고친 표':T.ask,'최근을 따르는 표':F.ask}; return {(w,n):100*st.mean(f(a,g)==(odd[a,g] if n=='예외' else R2[kind[a]][g]) for a,g in Z) for w,f in ans.items() for n,Z in sets.items() if Z}

def one_(j):
    global FX,SIDE,TG,UP; q,FX,SIDE,TG,UP=j; return go(q)
if __name__=='__main__':
    ex=ProcessPoolExecutor(os.cpu_count())
    W=(('단서512',(512,16,4,4,'이상적',4,.2,.05),16),('단서32',(32,8,2,2,'이상적',1,.5,0),40))
    if mode=='작은판': W=W[1:]
    I=(6,8,32,4); CF={'고르기':(('실수, 40x40',(0,0,0,0),40,0,.1),('실수, 16x16',(0,0,0,0),16,0,.1),('실수, 16x16, 걸음 1/8',(0,0,0,0),16,0,.125),('6비트, 16x16, 걸음 6/64',I,16,16,.1),('6비트, 16x16, 걸음 7/64',I,16,16,7/64),('6비트, 16x16, 걸음 8/64',I,16,16,.125)),'작은판':(('실수, 40x40',(0,0,0,0),40,0,.1),('6비트, 5x5, 걸음 8/64',I,5,16,.125),('6비트, 4x4, 걸음 8/64',I,4,16,.125),('6비트, 3x3, 걸음 8/64',I,3,16,.125)),'확인':(('실수, 40x40',(0,0,0,0),40,0,.1),('6비트, 16x16, 걸음 8/64',I,16,16,.125))}[mode]
    B={}
    for n,fx,sd,tg_,up_ in CF:
        for w,q,N in W:
            R=list(ex.map(one_,[((lo_+i,)+q,fx,sd,tg_,up_) for i in range(N)])); z=[r['회로','옛것만 겪음'] for r in R]; B.setdefault(w,z); e=[x-y for x,y in zip(z,B[w])]; print(f'{n} | {w} | 옛것만 겪음의 짝 차이 {st.mean(e):+.1f} ± {(2.2 if N<20 else 2.02)*st.stdev(e)/N**.5 if any(e) else 0:.1f} |',' | '.join(f'{k} {st.mean(r["회로",k] for r in R if ("회로",k) in r):.1f}' for k in ('들음','옛것만 겪음','한 번도 안 겪음','안 바뀐 칸','예외') if any(("회로",k) in r for r in R)),flush=True)

    def show_life():
        pass
