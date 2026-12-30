"""python3 confirm.py 첫시드 삶수 물음수 결과.pkl"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); from spice import *
KN = dict(form=1,even=2,whole=1,**broad.dev('Knowm W (PCB)',verify=3)); TH = PCB['theta']; TWO = ('기본','버섯')
def born(s, w): W = real(s,**WORLD[w]) if 'name' in WORLD[w] else world(s,**WORLD[w]); return W,live(W,fair=1,rest=20,**KN)
def quick(j): s,w = j; W,m = born(s,w); return dict(y=W['y'],S=senses(W),none=none(W),tick=pulses(W,m,theta=TH),table=dated(W,m,[voices(m,a,g) for a,g,_ in W['Q']]))
def slow(j):
    s,w,n = j; W,m = born(s,w); S = state(m,W); J = np.random.default_rng(s).permutation(len(W['Q']))[:n]; r = dict(w=w,y=W['y'][J],c=np.array(W['c'])[J].astype(str),S=senses(W)[J],none=none(W)[J],tick=pulses(W,m,theta=TH)[J],table=dated(W,m,[voices(m,a,g) for a,g,_ in W['Q']])[J]); o = {k:[] for k in ('spice','소자차','어긋남')}
    for i in J: a,g,_ = W['Q'][i]; y,x = solve(m,S,a,g,seed=s,trace=True); o['spice'].append(y); o['소자차'].append(solve(m,S,a,g,seed=s,d2d=.3)); o['어긋남'].append(solve(m,S,a,g,seed=s,front=(x['fire'],x['hit']),vos=1e-3))
    return {**r,**{k:np.array(v)[:,:,None] for k,v in o.items()}}
def tell(R, T):
    ya = np.random.default_rng(5).integers(0,V,6000); ai = MLPClassifier((48,),max_iter=60,random_state=0).fit(senses(dict(s=10**7,y=ya)),ya); g = lambda D,k: np.concatenate([d[k] for d in D]); lg = lambda D: np.log(ai.predict_proba(g(D,'S'))+1e-6); L,y,c = lg(R),g(R,'y'),g(R,'c'); i = np.repeat(np.arange(len(R)),[len(d['y']) for d in R]); w = np.concatenate([[d['w']]*len(d['y']) for d in R]); OK = {}; a = g(R,'tick')[:,:,0]
    for n,t in (('기억 없음','none'),('표','table'),('칸 모의','tick'),('SPICE','tick'),('SPICE, 소자차 30%','tick'),('SPICE, 어긋남 1mV','tick')):
        k = {'SPICE':'spice','SPICE, 소자차 30%':'소자차','SPICE, 어긋남 1mV':'어긋남'}.get(n,t); u = plus(lg(T),g(T,t).astype(float),g(T,'y')); ok = OK[n] = ((np.concatenate([L[:,:,None],g(R,k)],2)@u).argmax(1) == y).astype(float); print(f'{n:18s} {100*ok.mean():.1f} |',' '.join(f'{q} {100*ok[c==q].mean():.1f}' for q in KIND if (c==q).any()))
    for n,k in (('SPICE','spice'),('소자차 30%','소자차'),('어긋남 1mV','어긋남')): b = g(R,k)[:,:,0]; z = (a > 0)|(b > 0); h = (a.max(1) > 0); print(f'{n}: 상관 {np.corrcoef(a[z],b[z])[0,1]:.3f}, 차의 평균 {(b-a)[z].mean():+.1f}칸, 흩어짐 {(b-a)[z].std():.1f}칸, 가장 긴 답이 같음 {100*(a.argmax(1)==b.argmax(1))[h].mean():.1f}%')
    O = (OK,c,w,i); [diff(*O,p,q) for p,q in (('SPICE','칸 모의'),('SPICE','기억 없음'),('SPICE','표'),('SPICE, 소자차 30%','칸 모의'),('SPICE, 어긋남 1mV','칸 모의'))]; diff(*O,'SPICE','기억 없음','안 겪음')
if __name__ == '__main__':
    lo,n,q = map(int,sys.argv[1:4]); f = Path(sys.argv[4])
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        T = list(ex.map(quick,[(lo+100+i,w) for i in range(40) for w in TWO])); R = []
        for r in ex.map(slow,[(lo+i,w,q) for i in range(n) for w in TWO]): R.append(r); pickle.dump((R,T),open(f,'wb'))
    print('물음',sum(len(r['y']) for r in R)); tell(R,T)
