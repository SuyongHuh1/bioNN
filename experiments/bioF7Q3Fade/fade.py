"""옅어짐을 둘로 나눈 Q3-Join. python3 fade.py parts 첫시드 | keep 첫시드 | ai 첫시드
parts: 종류 48의 성긴 세계에서 규칙과 세포 수를 따로 바꾼다. keep: 얻었던 것을 잃지 않나. ai: 신경망의 점수에 더한 이득"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']; from pathlib import Path; PICK=ARGS[2] if len(ARGS)>2 else '나눔, 세포 48'; H_=Path(__file__).resolve().parent.parent; sys.path[:0]=[str(H_/'bioF7Q3Join')]
from join import *; sys.path[:0]=[str(H_/'bioF7Q3Paper')]; import ai as Z
OLD=dict(TAIL,own=2,readb=1,gate=.2,D=32); NEW=dict(OLD,act=1,wd=.2,all=.03,D=48); SETS={'옛 규칙, 세포 32':OLD,'옛 규칙, 세포 48':dict(OLD,D=48),'나눔, 세포 32':dict(NEW,D=32),'나눔, 세포 48':NEW}
SP={'상황 16':dict(A=384,K=48),'상황 32':dict(A=384,K=48,G=32),'단서 1536':dict(A=1536,K=48)}; D3=[d for d in DEV if d.split(' ')[0].split('/')[0] in ('FeFET','AlOx','EpiRAM')]
def grow(W,s,d,k): return Join(W['A'],W['G'],s+1,d,**k).live(W['e1'],8).live([],20).live(W['e2'],2).live([],4)
def part(j):
    s,w,d=j; W=lm.qw.world(s,**SP[w]); u=np.array(W['c'])=='안 겪음'; q=[(a,g) for a,g,_ in np.array(W['Q'],object)[u]]; y=W['y'][u]; f=lambda P: 100*np.mean([P[a,g]==v for (a,g),v in zip(q,y)]); return [f(grow(W,s,d,k).out()) for k in SETS.values()]+[100*((Z.near(W,20)@Z.LOGW).argmax(1)==W['y'])[u].mean()]
def c2(z): z=np.array(z); return f'{z.mean():+.1f} ± {1.96*z.std(ddof=1)/len(z)**.5:.1f}'
def told(W,m): o=np.zeros(8,np.float32); T=np.zeros((len(W['Q']),4)); [(Z.jn.LJ.tell(m.p,int(a),int(g),o.ctypes.data),T.__setitem__(i,o[:4]+2*o[4:])) for i,(a,g,*_) in enumerate(W['Q'])]; return T[:,:,None]
def one(j):
    s,wk=j; W=Z.real(s,**wk) if 'name' in wk else Z.world(s,**wk); r=dict(y=W['y'],c=np.array(W['c']).astype(str),S=Z.senses(W)); r['검색']=np.log(Z.near(W,20)@Z.LOGW+1)[:,:,None]
    for n in ('옛 규칙, 세포 32',PICK): r[n]=told(W,grow(W,s,D3[0] if D3[0].startswith('FeFET') else next(d for d in D3 if d.startswith('FeFET')),SETS[n]))
    return r
if __name__=='__main__':
    q,lo=ARGS[0],int(ARGS[1])
    if q=='parts':
        for d in D3:
            for w,n in ((('상황 16',60),('상황 32',60),('단서 1536',24)) if len(ARGS)<3 else (('상황 16',120),('상황 32',120))): R=np.array(pool(part,[(lo+i,w,d) for i in range(n)])); m=R.mean(0); print(d[:6],w,'| '+' | '.join(f'{k} {x:.1f}' for k,x in zip([*SETS,'검색'],m)),'| 규칙만(세포 32)',c2(R[:,2]-R[:,0]),'세포만',c2(R[:,1]-R[:,0]),'둘 다',c2(R[:,3]-R[:,0]),'검색보다',c2(R[:,3]-R[:,4]),flush=True)
    if q=='keep':
        S={k:SETS[k] for k in ('옛 규칙, 세포 32',PICK)}; a,b=S
        for d in D3:
            X=pool(exam,[(lo+i,[d],S,(0,.2)) for i in range(40)]); f=lambda n,r: np.array([100*np.mean([np.array(w[f'{d}|{n}|{x}/{y}|{r}|changed'])*np.array(w[f'{d}|{n}|{x}/{y}|{r}|exception']) for x,y in CE3]) for w in X]); print(d[:6],'예외와 변화',*[f'| 엇갈림 {r}: {f(a,r).mean():.1f} → {f(b,r).mean():.1f} ({c2(f(b,r)-f(a,r))})' for r in (0,.2)],flush=True)
            M=table2(pool(life2,[(w,lo+i,[d],S) for w in [*WORLD,'same','traits','face'] for i in range(20)])); g=lambda n: small(M,d+'|'+n)[:,:,:5]; t=lambda n: np.nanmean(g(n),2).mean(0); print(d[:6],f'여덟 세계 {t(a).mean():.1f} → {t(b).mean():.1f} ({c2(t(b)-t(a))})','종류별 '+' '.join(f'{k} {c2(np.nanmean(g(b)-g(a),0)[:,i])}' for i,k in enumerate(KIND)),flush=True)
            for z in ('same','traits','face'): A,B=(np.array(M[d+'|'+n][z]) for n in (a,b)); print(d[:6],z,'안 겪음',f'{A[:,1].mean():.1f} → {B[:,1].mean():.1f} ({c2(B[:,1]-A[:,1])})','바뀜',f'{A[:,4].mean():.1f} → {B[:,4].mean():.1f} ({c2(B[:,4]-A[:,4])})',flush=True)
    if q=='ai':
        ya=np.random.default_rng(5).integers(0,V,6000); ai=Z.MLPClassifier((48,),max_iter=60,random_state=0).fit(Z.senses(dict(s=10**7,y=ya)),ya); LP=lambda D: np.concatenate([np.log(ai.predict_proba(d['S'])+1e-6) for d in D]); cat=lambda D,k: np.concatenate([d[k] for d in D])
        F=pool(one,[(lo+i,WORLD[w]) for w in WORLD for i in range(20)]); E={w:pool(one,[(lo+100+i,SP[w]) for i in range(n)]) for w,n in (('상황 16',150),('상황 32',100),('단서 1536',30))}; T=pool(one,[(lo+300+i,WORLD[w]) for w in WORLD for i in range(40)]); G={}
        for k in ('옛 규칙, 세포 32',PICK,'검색'):
            u=Z.plus(LP(F),cat(F,k).astype(float),cat(F,'y'))
            for w,D in [*E.items(),('여덟 세계',T)]: L=LP(D); y=cat(D,'y'); ok=100*(((np.concatenate([L[:,:,None],cat(D,k)],2)@u).argmax(1)==y).astype(float)-(L.argmax(1)==y)); qn=cat(D,'c')=='안 겪음'; i=np.repeat(np.arange(len(D)),[len(x['y']) for x in D]); G[k,w]=[np.array([ok[(i==j)&m].mean() for j in range(len(D)) if ((i==j)&m).any()]) for m in (qn,np.ones(len(qn),bool))]
        for w in [*E,'여덟 세계']: a,b,s=(G[k,w] for k in ('옛 규칙, 세포 32',PICK,'검색')); print(w,*[f'| {t}: 옛 {c2(a[i])} 새 {c2(b[i])} 검색 {c2(s[i])} 새-옛 {c2(b[i]-a[i])}' for i,t in enumerate(('겪지 않은 것','전체'))],flush=True)
