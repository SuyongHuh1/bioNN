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
    lo,N = int(sys.argv[1]),int(sys.argv[2]); P = dict(ref=1,mineok=1,one=1,judge=0)
    for A,gp in ((2048,0),(2048,2),(4096,2)):
        for n,v in (('기준',{}),('옮김',dict(move=.3)),('두 얼굴',dict(faces=1)),('예외',dict(exc=.1)),('우연 20%',dict(chance=.2))):
            if A == 4096 and n in ('예외','기준'): continue
            print(f"\n단서 {A}, {'붐빔' if gp == 0 else '보통'}, {n}"); w = dict(A=A,gap=gp,naps=20 if A == 4096 else 5,**v); show([('앞 회로',w,P,0),('고친 회로',w,{},0),('  강하 없음',w,dict(rho=0),0)],range(lo,lo+(1 if A == 4096 else N)))
