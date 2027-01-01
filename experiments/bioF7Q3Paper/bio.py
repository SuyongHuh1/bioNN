"""뼈대 문서(05, 06)와 맞대어 나온 물음 넷을 Q3-Join에서 잰다.
python3 bio.py curve|cells|peers|hand 첫시드 수. curve: 맥락이 쌓이는 모양과 최적의 증거. cells: 공유 세포가 공통된 것만 남기며 자라나. peers: 몇 명이 동의해야 접점이 비나. hand: 답 하나와 증거, 세계마다의 이득"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']; from ai import *
jn.LJ.drive.argtypes=[C.c_void_p,C.c_void_p]; P_=.25; EPS,R0=.1,.25; KA=1-EPS*V/(V-1); QQ=P_+(1-P_)*KA**2
def opt(n,f): o=R0/(1-R0)*(QQ/P_)**(n-f)*((1-QQ)/(1-P_))**f; s=o/(1+o); return np.log((P_+(1-P_)*KA*s)/(P_-P_*KA*s))
def drive(m): o=np.zeros(m.A*32,np.float32); jn.LJ.drive(m.p,o.ctypes.data); return o.reshape(m.A,32)
def pool_(f,J):
    with ProcessPoolExecutor(os.cpu_count()) as ex: return list(ex.map(f,J,chunksize=2))
N_=[(n,f) for n in (0,1,2,4,8,12) for f in sorted({0,n//4,n//2,3*n//4,n})]
def curve1(j):
    s,dev=j; r=np.random.default_rng(s*17+3); o=[]
    for n,f in N_:
        x=r.integers(0,V,n); u=int(r.integers(V)); z=x.copy(); b=r.permutation(n)[:f]; z[b]=(x[b]+r.integers(1,V,f))%V
        e=[(0,g,int(x[g])) for g in range(n) for _ in range(3)]+[(1,g,int(z[g])) for g in range(n) for _ in range(3)]+[(1,n,u)]*3; e=[e[i] for i in r.permutation(len(e))]
        m=jn.Join(2,n+1,s*31+n*7+f,dev,**J2).live(e,8).live([],12); E=told(dict(Q=[(0,n)]),m)[0].sum(1); o.append(E[u]-np.delete(E,u).mean())
    return o
def cells1(j):      # 세포마다 켜는 단서들의 종류가 얼마나 고른가. 이름표를 섞은 것과 견준다
    s,dev=j; W=world(s); k=W['kind']; r=np.random.default_rng(s); m=jn.Join(W['A'],W['G'],s+1,dev,**J2); o=[]; e=W['e1']; cut=[0]+[len(e)*i//8 for i in (1,2,4,8)]; seen=np.zeros((W['A'],W['G']),bool)
    def look():
        U=drive(m); T=U.sum(0); on=T>.1*T.max(); pur=lambda q: np.average([max(np.bincount(q,U[:,d]))/T[d] for d in np.where(on)[0]],weights=T[on]); cues=np.average((T[on]**2)/(U[:,on]**2).sum(0),weights=T[on])
        n=U/np.maximum(np.linalg.norm(U,axis=1,keepdims=True),1e-9); S=n@n.T; same=(k[:,None]==k)&~np.eye(len(k),dtype=bool); ag=np.argwhere(seen); own=np.mean([told(dict(Q=[x]),m)[0][:,1].max()>0 for x in ag]) if len(ag) else np.nan
        return [pur(k),np.mean([pur(r.permutation(k)) for _ in range(5)]),cues,S[same].mean(),S[k[:,None]!=k].mean(),own,(U>.1*U.max()).sum(1).mean()]
    o.append(look())
    for a,b in zip(cut,cut[1:]):
        for a_,g_,_ in e[a:b]: seen[a_,g_]=True
        m.live(e[a:b],max(1,8*(b-a)//len(e))); o.append(look())
    m.live([],20); o.append(look()); return o
WHO=('동료가 어긋남','동료가 말이 없음','동료 1명 동의','동료 2명 동의','동료 4명 동의','동료 8명 동의')
def peers1(j):      # 나는 새 상황에서 v를 한 번 겪는다. 같은 종류의 동료가 그동안 무엇을 말했는지만 다르다. 다른 종류는 v도 u도 아닌 답을 말한다. 뒤의 이틀은 같은 동료 넷이 u를 말한다
    s,dev=j; r=np.random.default_rng(s*7+1); K,M,G=4,9,13; kind=np.repeat(np.arange(K),M); rule=r.integers(0,V,(K,G)); e=[(a,g,int(rule[kind[a],g])) for a in range(K*M) for g in range(G-1) if r.random()<.6 for _ in range(2)]; e=[e[i] for i in r.permutation(len(e))]
    m0=jn.Join(K*M,G,s+1,dev,**J2).live(e,8).live([],12); g=G-1; v=int(r.integers(V)); u=(v+1)%V; oth=[(a,g,(v+2+int(kind[a])%2)%V) for a in range(M,K*M,3)]; o=[]
    for w,(k,y) in enumerate(((4,u),(0,v),(1,v),(2,v),(4,v),(8,v))):
        m=m0.copy(w+1); q=[]
        for day in range(3):
            ep=[(0,g,v)]*(day==0)+[(a,g,y) for a in range(1,k+1)]+oth; m.live([ep[i] for i in r.permutation(len(ep))],1).live([],4); q.append(float(told(dict(Q=[(0,g)]),m)[0][:,1].max()==0))
        q.append(float(m.out()[0,g]==v))
        for day in range(2): ep=[(a,g,u) for a in range(1,5)]+oth; m.live([ep[i] for i in r.permutation(len(ep))],1).live([],4)
        o.append(q+[float(m.out()[0,g]==u),float(m.out()[0,g]==v)])
    return o
def hand1(j):
    s,wk,_=j; W=real(s,**wk) if 'name' in wk else world(s,**wk); r=dict(y=W['y'],c=np.array(W['c']).astype(str),S=senses(W)); r['기억 없음']=none(W); T=told(W,grown(W,s,DV['']))
    E=T[:,:,0]+KAP*T[:,:,1]; h=T[:,:,1].max(1)>0; b=np.where(h,T[:,:,1].argmax(1),T[:,:,0].argmax(1)); r['답 하나']=np.eye(V)[b][:,:,None]; r['증거']=E[:,:,None]; return r
if __name__=='__main__':
    q,lo,n=ARGS[0],int(ARGS[1]),int(ARGS[2])
    if q=='curve':
        t=np.array([opt(*x) for x in N_]); print('함께 겪음/어긋남'.ljust(18),' '.join(f'{a}/{f}'.rjust(5) for a,f in N_)); print('최적의 증거'.ljust(18),' '.join(f'{x:5.2f}' for x in t))
        for k,d in DV.items():
            R=np.array(pool_(curve1,[(lo+i,d) for i in range(n)])); M=R.mean(0); print(('Q3-Join'+k).ljust(18),' '.join(f'{x:5.2f}' for x in M),f'| ±{1.96*(R.std(0)/n**.5).max():.2f} | 이론과의 상관 {np.corrcoef(M,t)[0,1]:.3f}, 가장 잘 맞는 배율 {(M@t)/(t@t):.2f} | 모두 맞음만: 상관 {np.corrcoef(M[[i for i,x in enumerate(N_) if x[1]==0]],t[[i for i,x in enumerate(N_) if x[1]==0]])[0,1]:.3f}',flush=True)
    if q=='cells':
        for k,d in DV.items():
            R=np.array(pool_(cells1,[(lo+i,d) for i in range(n)])); M=np.nanmean(R,0); print('Q3-Join'+k); [print(f'  {h:8s} 순도 {x[0]:.2f} (섞으면 {x[1]:.2f}) | 세포를 켜는 단서의 수 {x[2]:5.1f} | 닮음: 같은 종류 {x[3]:.2f} 다른 종류 {x[4]:.2f} | 접점에 남은 기록 {100*x[5]:.0f}% | 단서가 켜는 세포 {x[6]:.1f}') for h,x in zip(('처음','1/8','1/4','1/2','모두','쉰 뒤'),M)]; z=R[:,-1,0]-R[:,-1,1]; print(f'  순도 - 섞은 것 {ci_(z)}',flush=True)
    if q=='peers':
        for k,d in DV.items():
            R=100*np.array(pool_(peers1,[(lo+i,d) for i in range(n)])).mean(0); print('Q3-Join'+k); [print(f'  {a:12s}: 접점이 빔 1일 {x[0]:.0f} 2일 {x[1]:.0f} 3일 {x[2]:.0f} | 사흘 뒤 v라 답함 {x[3]:.0f} | 동료 넷이 이틀 u를 말한 뒤 u {x[4]:.0f} v {x[5]:.0f}') for a,x in zip(WHO,R)]; sys.stdout.flush()
    if q=='hand':
        cut=n//3; R=pool_(hand1,[(lo+i,WORLD[w],0) for w in WORLD for i in range(n)]); R={w:R[i*n:(i+1)*n] for i,w in enumerate(WORLD)}; OK,c,w,i=judge(R,['기억 없음','답 하나','증거'],cut=cut); H=' / 더하기'
        for t in (None,'안 겪음'): diff(OK,c,w,i,'증거'+H,'답 하나'+H,t)
        for x in WORLD: z=w==x; print(x,end=' '); diff({k:v[z] for k,v in OK.items()},c[z],w[z],i[z],'증거'+H,'기억 없음'+H,'안 겪음')
