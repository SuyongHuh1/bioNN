"""Are the two ifs only a way to make up for too few rests? Same life, same experiences, more rests spread through it."""
from battery import *
W = ['규칙 넷에 하나가 바뀌고 한 번 뒤','단서 30%가 무리를 옮김','여러 가지가 한꺼번에','결과가 70:30으로 갈림','맥락에 따라 무리가 다름','무리 40개']
def g(j):
    n,kw,s,k = j; x = SIT[n](s); m = Local(x['A'],x['G'],x['width'],s,**{**x['net'],**kw}); drive(m,x['ep'],random.Random(s*7+2),**{**x['kw'],'naps':k}); hit = lambda P: 100*sum(m.read(*p) == {(e[0],str(e[1]),str(e[2]))} for p,e in P)/len(P); return hit(x['seen']),hit(x['new']),weigh(m,len({(a,g_) for a,g_,*_ in x['ep']}))['비트']
def show(Z, S, K, W=W):
    J = [(n,kw,s,k) for _,kw in Z for k in K for n in W for s in S]
    with ProcessPoolExecutor(2) as ex: R = iter(list(ex.map(g,J)))
    print('겪은 것/새 조합/비트\n'+' '*24+''.join(f'{n[:10]:>20s}' for n in W))
    for a,_ in Z:
        for k in K: print(f'{a} 밤 {k:3d}'.ljust(24)+''.join((lambda r: f"{st.mean(z[0] for z in r):8.1f}/{st.mean(z[1] for z in r):5.1f}/{st.mean(z[2] for z in r):4.1f}")([next(R) for _ in S]) for n in W),flush=True)
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); b = dict(REF,tag=0,join=3.5,spare=1,hear=1,back=1,early=1,copy=2,stay=1)
    show([('앞 회로',REF),('교차점',ARMS['cross']),('여덟 배 뺌',ARMS['one']),('둘 다 뺌',ARMS['bare'])],range(lo,lo+N),(5,20))
