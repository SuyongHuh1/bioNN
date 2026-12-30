"""소식 퍼지기: 맥락 몇의 뜻이 무리마다 바뀌고 일부 단서만 새것을 겪는다. 나머지에게 묻는다. python3 news.py 시드 개수"""
import sys; lo_,n_=int(sys.argv[1]),int(sys.argv[2]); sys.argv=['q','x','0','1']
exec(open('audit.py').read().split("if __name__=='__main__':\n    S=")[0])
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
    s,A,G,K,V,d,ch,heard,exc=j; circuit(); L.aud(0,0,0,0); import mem; r=random.Random(s*17+3)
    while True:
        R=[[r.randrange(V) for _ in range(G)] for _ in range(K)]
        if min(sum(x!=y for x,y in zip(R[p],R[q])) for p in range(K) for q in range(p))>=G/2: break
    kind=[i%K for i in range(A)]; P=[(a,g) for a in range(A) for g in range(G)]; r.shuffle(P); old=set(P[:round(.6*len(P))]); odd={p:(R[kind[p[0]]][p[1]]+r.randrange(1,V))%V for p in sorted(old) if r.random()<exc}; e1=[(a,g,odd.get((a,g),R[kind[a]][g])) for a,g in sorted(old) for _ in range(3)]; r.shuffle(e1)
    C_=r.sample(range(G),ch); R2=[list(x) for x in R]
    for k in range(K):
        for g in C_: R2[k][g]=(R[k][g]+r.randrange(1,V))%V
    H_={(a,g) for a in range(A) for g in C_ if r.random()<heard}; e2=[(a,g,R2[kind[a]][g]) for a,g in sorted(H_) for _ in range(3)]; r.shuffle(e2)
    m=mem.Mem(A,G,s,**DV[d]); SET['broad']=(L,*SET['broad'][1:]); m.live(e1,8); m.live([],2); m.live(e2,2); m.live([],8); T=TimeTable(e1+e2); F=Fresh(e1+e2)
    sets={'들음':[p for p in H_],'옛것만 겪음':[(a,g) for a,g in old if g in C_ and (a,g) not in H_ and (a,g) not in odd],'한 번도 안 겪음':[(a,g) for a in range(A) for g in C_ if (a,g) not in old and (a,g) not in H_],'안 바뀐 칸':[(a,g) for a,g in old if g not in C_ and (a,g) not in odd],'예외':[(a,g) for a,g in odd if g not in C_]}
    ans={'회로':lambda a,g:m.ask(a,g)[0],'고친 표':T.ask,'최근을 따르는 표':F.ask}; return {(w,n):100*st.mean(f(a,g)==(odd[a,g] if n=='예외' else R2[kind[a]][g]) for a,g in Z) for w,f in ans.items() for n,Z in sets.items() if Z}
if __name__=='__main__':
    ex=ProcessPoolExecutor(os.cpu_count())
    for A,G,K,V,ch,h,ex_ in ((24,8,2,2,1,.5,0),(32,8,2,2,1,.25,0),(32,8,2,2,1,.5,0),(512,16,4,4,4,.2,.05),(512,16,16,4,4,.2,.05)):
        for d in ('이상적','Knowm'):
            Rr=list(ex.map(go,[(s,A,G,K,V,d,ch,h,ex_) for s in range(lo_,lo_+(n_ if A<100 else 8))])); print(f'== 단서{A} 맥락{G} 무리{K} 값{V} 들은 몫 {h} {d}')
            for w in ('회로','고친 표','최근을 따르는 표'): print('  ',w,' | '.join(f'{n} {st.mean(r[w,n] for r in Rr if (w,n) in r):.1f}' for n in ('들음','옛것만 겪음','한 번도 안 겪음','안 바뀐 칸','예외') if any((w,n) in r for r in Rr)),flush=True)
