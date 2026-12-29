"""What really happened in one life, for one experience. python3 count.py first worlds > counts.json"""
import os, sys, json; from world import *; import mem, broad; from concurrent.futures import ProcessPoolExecutor
W_ = {'사물 384, 종류 12':dict(A=384),'사물 1536, 종류 12':dict(A=1536),'사물 1536, 종류 48':dict(A=1536,K=48),'버섯':dict(name='mushroom'),'숫자 8x8':dict(name='optdigits')}; EPI = dict(form=1,even=2,whole=1,**broad.dev('EpiRAM (SiGe)',verify=3)); L5.bill.argtypes = [C.c_void_p,C.c_void_p]
def f(j):
    n_,s = j; wk = W_[n_]; W = real(s,**wk) if 'name' in wk else world(s,**wk); A,G = W['A'],W['G']; m = live(W,fair=1,rest=20,**EPI); o = (C.c_double*11)(); L5.bill(m.m.m,o); n = len(W['e1']+W['e2']); K = lists(W); B = lastof(W)
    q = (C.c_int*64)(); w = (C.c_float*64)(); T = [[q[i] for i in range(L5.ties(m.m.m,a,q,w))] for a in range(A)]; z = Counter(c for t in T for c in t); t = toll(m); h = B >= 0
    full = np.mean([sum(h[:,g2].sum() for g2 in range(G) if h[a,g2]) for a,g,_ in W['Q']])
    return {'경험':n,'맥락':G,'단서마다 겪은 맥락':h.sum(1).mean(),'펄스':sum(o[:3])/n,'쓴 접점':sum(o[3:6])/n,'쓴 접점, 제 것':o[3]/n,'쓴 접점, 세포의 말':o[4]/n,'쓴 접점, 묶임':o[5]/n,'닿은 세포':o[6]/n,'접점 틱':o[7]/n,'그 가운데 빈 세포':o[9]/n,'구동한 줄':o[8]/n,'맥박':o[10]/n,'흐른 것':sum(v for k,v in t.items() if k.startswith('흐른') or k.startswith('되돌린'))/n,'물음 항목':np.mean([sum(z[c]+G for c in T[a]) for a,_,_ in W['Q']]),'물음 줄':np.mean([1+len(T[a])+sum(z[c] for c in T[a]) for a,_,_ in W['Q']]),'검색 항목, 모두':full,'검색 항목, 세 곳':K['묻기3'],'검색 항목, 한 곳':K['묻기'],'정리 항목, 무리':K['만들기']/n,'켜진 세포':len(z)}
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); ks = list(W_)
    with ProcessPoolExecutor(os.cpu_count()) as ex: R = list(ex.map(f,[(k,lo+i) for k in ks for i in range(N)]))
    print(json.dumps({k:{q:float(np.mean([r[q] for r in R[N*i:N*i+N]])) for q in R[0]} for i,k in enumerate(ks)},ensure_ascii=False,indent=1))
