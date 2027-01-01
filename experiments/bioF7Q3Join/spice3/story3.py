"""동료의 말이 엇갈리는 삶을 부품까지 트랜지스터인 회로(../spice2/real.py)로 산다. 단서 8(동료 셋), 상황 5, 세포 6. 동료의 말 하나하나가 RHO의 확률로 다른 답으로 바뀐다.
python3 story3.py 첫시드 끝시드 결과.jsonl | python3 story3.py rule 첫시드 끝시드: 같은 세계와 같은 말을 규칙 모형으로(세계마다 다르게 만든 소자 200벌)"""
import sys,time,json,copy; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parent.parent/'spice2')]
from real import *; from tiny import tiny
A_,N_,D_,RHO,K_,L_=8,4,6,.2,2,2
def days(s,sc,u,v,M,rho=RHO):
    for t in range(K_+L_):
        w=v if sc=='changed' and t<K_ else u; r=np.random.default_rng([s,t]); ep=([(0,N_,v)] if t<K_ else [])+[(c,N_,int((w+r.integers(1,V))%V) if r.random()<rho else w) for c in M]; yield [ep[i] for i in r.permutation(len(ep))]
def life(s):
    t0=time.time(); e,v,u,z,M,O=tiny(s,A_,N_,A_//2-1); m0=Real(A_,N_+1,D_,s+1).live(e,6).live([],2); o=dict(seed=s,v=v,u=u,M=M,base=float(np.mean([m0.ask(a,g)==y for a,g,y in e]))); i=(0,N_)
    for sc in ('changed','exception'):
        m=copy.deepcopy(m0); m.r=np.random.default_rng([s,len(sc)]); m.film=[]; m.log=[]; o[sc+' said']=[]
        for t,ep in enumerate(days(s,sc,u,v,M)):
            if t==K_: q=m.pass_(*i,learn=False); o[sc+' before']=(float(m.c[i].max()),bool(q['em']),m.ask(*i))
            o[sc+' said'].append(ep); m.live(ep,1,True,i).live([],3,True,i)
        o[sc]=m.ask(*i); o[sc+' right']=o[sc]==(v if sc=='exception' else u); o[sc+' film']=m.film; o[sc+' end']=float(m.c[i].max())
        L=m.log; P=np.exp([q['b']-q['b'].max() for q in L]); P/=P.sum(1,keepdims=True); E=np.array([q['y'] for q in L]).round()-P; S=np.array([q['e']/q['z'] for q in L]); o[sc+' err']=[float(abs(S-E).mean()),float(abs(S-E).max())]
    o['seconds']=time.time()-t0; return o
def rule(s):
    from join import Join,TAIL
    e,v,u,z,M,O=tiny(s,A_,N_,A_//2-1); R=[]
    for c in range(200):
        x=[]
        for sc in ('changed','exception'):
            m=Join(A_,N_+1,100000+1000*(s%1000)+c,'FeFET (HZO)',**dict(TAIL,own=2,readb=1,gate=.2,D=D_)); m.live(e,6).live([],2)
            for ep in days(s,sc,u,v,M): m.live(ep,1).live([],3)
            x.append(bool(m.out()[0,N_]==(u if sc=='changed' else v)))
        R.append(x)
    R=np.array(R); return dict(seed=s,changed=float(R[:,0].mean()),exception=float(R[:,1].mean()),both=float(R.all(1).mean()))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        if sys.argv[1]=='rule':
            R=list(ex.map(rule,range(int(sys.argv[2]),int(sys.argv[3])))); [print(json.dumps(r)) for r in R]; print('#','평균',{k:round(float(np.mean([r[k] for r in R])),3) for k in ('changed','exception','both')}); sys.exit()
        a,b=map(int,sys.argv[1:3]); out=Path(sys.argv[3]); done={json.loads(l)['seed'] for l in out.open()} if out.exists() else set()
        for f in as_completed([ex.submit(life,s) for s in range(a,b) if s not in done]):
            o=f.result(); print(o['seed'],'base %.2f'%o['base'],*[f"| {w}: {'맞음' if o[w+' right'] else '틀림'} 접점 {o[w+' before'][0]:.2f}->{o[w+' end']:.2f}" for w in ('changed','exception')],'| e err %.3f'%o['changed err'][0],'%.0fs'%o['seconds'],flush=True); out.open('a').write(json.dumps(o)+'\n')
