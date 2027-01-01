"""확인. python3 confirm.py all 첫시드 | rivals 첫시드 수"""
import sys,pickle; from bench import *
NEW=dict(B,act=1,wd=.3,ud=.1,co=.03,all=.01,shock=20,sure_=.5,D=48); S2={'지금':B,'새 규칙':NEW}
ci_=lambda z: (lambda z: f'{z.mean():+.1f} ± {1.96*z.std(ddof=1)/len(z)**.5:.1f}')(np.asarray(z,float))
def factor(W,lam,r=32,it=300):      # 기록을 모두 두고 배정도로 끝까지 맞추는 행렬 분해(소프트맥스, 아담)
    A,G=W['A'],W['G']; rg=np.random.default_rng(1); N=np.zeros((A,G,V)); [N.__setitem__((a,g,v),N[a,g,v]+1) for a,g,v in W['e1']]; n=N.sum(2,keepdims=True); P=[.3*rg.standard_normal((A,r)),.3*rg.standard_normal((G*V,r)),np.zeros((G*V,1))]; m=[0*p for p in P]; q=[0*p for p in P]
    for t in range(1,it+1):
        x=(P[0]@P[1].T+P[2].T).reshape(A,G,V); p=np.exp(x-x.max(2,keepdims=True)); p/=p.sum(2,keepdims=True); e=(n*p-N).reshape(A,-1); g=[e@P[1]+lam*P[0],e.T@P[0]+lam*P[1],e.sum(0)[:,None]+lam*P[2]]
        for i in range(3): m[i]=.9*m[i]+.1*g[i]; q[i]=.999*q[i]+.001*g[i]**2; P[i]-=.03*m[i]/(1-.9**t)/(np.sqrt(q[i]/(1-.999**t))+1e-8)
    return (P[0]@P[1].T+P[2].T).reshape(A,G,V).argmax(2)
def rival(j):
    F,s=j; W=mk(F,s); A,G=W['A'],W['G']; r=np.random.default_rng(s); N=np.zeros((A,G,V)); [N.__setitem__((a,g,v),N[a,g,v]+1) for a,g,v in W['e1']]; c=W['z']@(V**np.arange(F)); T=np.einsum('ab,bgv->agv',(c[:,None]==c).astype(float),N); u=W['cat']==1; acc=lambda P:100*(P==W['Z'])[u].mean()
    return F,[acc((T+1e-3*r.random(T.shape)).argmax(2)),max(acc(find(W,t,p)) for t in (5,20,60,0) for p in (1,3)),max(acc(factor(W,l)) for l in (1,3,8)),acc(grow(W,s,DF,B).out()),acc(grow(W,s,DF,NEW).out())]
if __name__=='__main__':
    q,lo=sys.argv[1],int(sys.argv[2])
    if q=='all':
        O=run(S2,lo,ne=40,nl=16,nm=24,Fs=(1,2,3,4,5,6,8),dev=[d for d in DEV if d[:5] in ('FeFET','AlOx/','EpiRA')],say=False)
        for d in dict.fromkeys(k[0] for k in O):
            a,b=O[d,'지금'],O[d,'새 규칙']; print(f'\n== {d}'); big=lambda o,i: np.mean([o[w][:,i] for w in ('same','traits','face')],0)
            for n,x,y in [('예외와 변화, 한목소리',a['예외0'],b['예외0']),('예외와 변화, 20% 엇갈림',a['예외.2'],b['예외.2']),('여덟 세계',a['여덟'],b['여덟']),('여덟 세계, 소식을 못 들음',a['못들'],b['못들']),('큰 세계 셋, 겪지 않음',big(a,0),big(b,0)),('큰 세계 셋, 바뀜',big(a,1),big(b,1)),('종류 48, 상황 32',a['종류48'],b['종류48'])]+[(f'섞인 특징 {F}',a[F],b[F]) for F in (1,2,3,4,5,6,8)]: print(f'{n:18s} {np.mean(x):.1f} → {np.mean(y):.1f} ({ci_(np.array(y)-np.array(x))})')
    if q=='rivals':
        n=int(sys.argv[3]); R=pool(rival,[(F,lo+i) for F in (1,2,3,4,5,6,8) for i in range(n)]); print('특징 | 모든 경우를 적은 표 | 가장 나은 검색 | 가장 나은 행렬 분해 | 지금 | 새 규칙 | 새 규칙−검색, 새 규칙−행렬 분해')
        for F in (1,2,3,4,5,6,8): M=np.array([v for f,v in R if f==F]); print(F,4**F,'| '+' | '.join(f'{x:.1f}' for x in M.mean(0)),'|',ci_(M[:,4]-M[:,1]),ci_(M[:,4]-M[:,2]),flush=True)
