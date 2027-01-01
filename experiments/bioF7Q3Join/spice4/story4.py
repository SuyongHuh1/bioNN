"""새 규칙의 회로로 사는 한 삶: 모두가 겪는 네 상황, 이틀의 겪음, 이틀의 소식. python3 story4.py 첫시드 끝시드 결과.jsonl [rough]"""
import sys,time,json,copy; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parent)]
from real4 import *; from tiny import tiny; sys.path[:0]=[str(Path(__file__).resolve().parent.parent/'spice')]; from story import days,A_,N_,D_
ROUGH=dict(vcmp=6e-3,vota=1.5e-3,gain=.3)
def life(s,k={}):
    t0=time.time(); e,v,u,z,M,O=tiny(s,A_,N_,A_//2-1); m0=Real(A_,N_+1,D_,s+1,**k).live(e,6).live([],2); o=dict(seed=s,v=v,u=u,M=M,base=float(np.mean([m0.ask(a,g)==y for a,g,y in e])),base_wipes=len(m0.wiped)); i=(0,N_)
    for sc in ('changed','exception'):
        m=copy.deepcopy(m0); m.r=np.random.default_rng([s,len(sc)]); m.film=[]; m.log=[]; m.wiped=[]
        for t,ep in enumerate(days(s,sc,u,v,M)):
            if t==2: q=m.pass_(*i,learn=False); o[sc+' before']=(float(m.c[i].max()),bool(q['em']),m.ask(*i)); w0=len(m.wiped)
            m.live(ep,1,True,i).live([],3,True,i)
        o[sc]=m.ask(*i); o[sc+' right']=o[sc]==(v if sc=='exception' else u); o[sc+' film']=m.film; o[sc+' end']=float(m.c[i].max()); o[sc+' mates']=[m.ask(c,N_) for c in M]; o[sc+' wipes']=[[g,N] for g,N in m.wiped]; o[sc+' wipes news']=len(m.wiped)-w0
        L=m.log; P=np.exp([q['b']-q['b'].max() for q in L]); P/=P.sum(1,keepdims=True); Y=np.array([q['y'] for q in L]).round(); E=Y-P; zz=np.array([q['z'] for q in L]); S=np.array([q['e'] for q in L])/zz[:,None]; want=m.k['wipe']*np.maximum(0,-E-m.k['sure'])*zz[:,None]*32*(1-Y); got=np.array([q['wipe'] for q in L]); on=want>.5; o[sc+' err']=[float(abs(S-E).mean()),float(abs(S-E).max())]; o[sc+' wipe err']=[int(on.sum()),float(abs(want-got)[on].mean()) if on.any() else None,int((got[~on]>0).sum())]
    o['seconds']=time.time()-t0; return o
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3]); out=Path(sys.argv[3]) if len(sys.argv)>3 else None; done={json.loads(l)['seed'] for l in out.open()} if out and out.exists() else set(); from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for f in as_completed([ex.submit(life,s,ROUGH if 'rough' in sys.argv else {}) for s in range(a,b) if s not in done]):
            o=f.result(); print(o['seed'],'base %.2f (지움 %d)'%(o['base'],o['base_wipes']),*[f"| {w}: {'맞음' if o[w+' right'] else '틀림'} 접점 {o[w+' before'][0]:.2f}->{o[w+' end']:.2f} 지움 {len(o[w+' wipes'])}(소식 {o[w+' wipes news']}) 오차 {o[w+' wipe err']}" for w in ('changed','exception')],'| e %.3f'%o['changed err'][0],'%.0fs'%o['seconds'],flush=True)
            if out: out.open('a').write(json.dumps(o,default=lambda x: x.item())+'\n')
