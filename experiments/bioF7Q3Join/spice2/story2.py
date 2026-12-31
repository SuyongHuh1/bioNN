"""../spice/story.py와 같은 삶을 부품까지 트랜지스터인 회로로 산다. python3 story2.py 첫시드 끝시드 결과.jsonl [rough]"""
import sys,time,json,copy; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parent)]
from real import *; from story import days,A_,N_,D_; from tiny import tiny
ROUGH=dict(vcmp=6e-3,vota=1.5e-3,gain=.3)      # 부품이 세 배 더 어긋난 경우
def life(s,k={}):
    t0=time.time(); e,v,u,z,M,O=tiny(s,A_,N_,A_//2-1); m0=Real(A_,N_+1,D_,s+1,**k).live(e,12).live([],4); o=dict(seed=s,v=v,u=u,M=M,base=float(np.mean([m0.ask(a,g)==y for a,g,y in e]))); i=(0,N_)
    for sc in ('changed','exception'):
        m=copy.deepcopy(m0); m.r=np.random.default_rng([s,len(sc)]); m.film=[]; m.log=[]; m.n={k:0 for k in m.n}
        for t,ep in enumerate(days(s,sc,u,v,M)):
            if t==2: q=m.pass_(*i,learn=False); o[sc+' before']=(float(m.c[i].max()),bool(q['em']),m.ask(*i))
            m.live(ep,1,True,i).live([],3,True,i)
        o[sc]=m.ask(*i); o[sc+' right']=o[sc]==(v if sc=='exception' else u); o[sc+' film']=m.film; o[sc+' end']=float(m.c[i].max()); o[sc+' n']=dict(m.n); o[sc+' mates']=[m.ask(c,N_) for c in M]
        L=m.log; P=np.exp([q['b']-q['b'].max() for q in L]); P/=P.sum(1,keepdims=True); E=np.array([q['y'] for q in L]).round()-P; S=np.array([q['e']/q['z'] for q in L]); o[sc+' err']=[float(abs(S-E).mean()),float(abs(S-E).max())]
    o['seconds']=time.time()-t0; return o
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3]); out=Path(sys.argv[3]) if len(sys.argv)>3 else None; done={json.loads(l)['seed'] for l in out.open()} if out and out.exists() else set(); from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for f in as_completed([ex.submit(life,s,ROUGH if 'rough' in sys.argv else {}) for s in range(a,b) if s not in done]):
            o=f.result(); print(o['seed'],'base %.2f'%o['base'],*[f"| {w}: {'맞음' if o[w+' right'] else '틀림'} 접점 {o[w+' before'][0]:.2f}->{o[w+' end']:.2f}" for w in ('changed','exception')],'| e err %.3f'%o['changed err'][0],'%.0fs'%o['seconds'],flush=True)
            if out: out.open('a').write(json.dumps(o)+'\n')
