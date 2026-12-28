"""Large circuits, crowded or not: how far is each from the same circuit without sagging wires?"""
from worlds import *
def g(j):
    w,kn,s,width = j; x = make(s,w); kn = dict(kn); m = Local(x['A'],x['G'],width or x['width'],s,**{**NEW,**kn}); peak = [0]; nap = m.nap
    def nap2(k=1): peak[0] = max(peak[0],L.widest(m.m,0)); nap(k)
    m.nap = nap2; drive(m,x['ep'],random.Random(s*7+2),**x['kw']); hit = lambda P: 100*sum(m.read(*p) == {(e[0],str(e[1]),str(e[2]))} for p,e in P)/len(P); B = m.bundles(); e = m.ev()
    return hit(x['seen']),hit(x['new']),peak[0],len(B),max(map(len,B.values()),default=0),e['자리 없음'],weigh(m,len({(a,g_) for a,g_,*_ in x['ep']}))['비트']
def show(Z, S):
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(g,[(w,k,s,wd) for _,w,k,wd in Z for s in S]))
    print(' '*30+'겪은 것  새 조합  가지에 최대  묶음  가장 큰 묶음  자리 없음  비트')
    for i_,(n,*_) in enumerate(Z): print(n.ljust(30)+' '.join(f'{st.mean(z):9.1f}' for z in zip(*R[len(S)*i_:len(S)*i_+len(S)])),flush=True)
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); W = [('2048 붐빔, 우연 20%',dict(A=2048,gap=0,chance=.2)),('2048 붐빔, 두 얼굴',dict(A=2048,gap=0,faces=1)),('2048 붐빔, 옮김',dict(A=2048,gap=0,move=.3)),('2048 두 얼굴, 무리 8',dict(A=2048,faces=1,K=8))]; V = [('전역 최저 (앞 회로)',dict(ref=2,sheet=0,pure=0,alone=0)),('제 줄만',dict(sheet=0,pure=0,alone=0)),('제 줄만+맥락 시트',{})]
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(g,[(w,k,s,0) for _,w in W for _,k in V for s in range(lo,lo+N)]))
    for i_,(n,_) in enumerate(W):
        for j_,(v,_) in enumerate(V): z = R[(i_*len(V)+j_)*N:(i_*len(V)+j_+1)*N]; print(f'{n:22s}{v:20s}',' '.join(f'{st.mean(q[c] for q in z):6.1f}' for c in range(len(z[0]))),flush=True)
