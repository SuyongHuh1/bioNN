"""한 삶: 모두가 겪는 네 상황 → 물음 상황에서 이틀(변화: 동료와 같은 말, 예외: 혼자 다른 말) → 이틀의 소식(둘에게 똑같음). 같은 바탕에서 갈라진다.
never lets go: 접점을 비우지 못하게 함. no chance: 쉴 때 확률로 쓰지 않고 축전기를 그냥 비움. python3 story.py 첫시드 끝시드 결과.jsonl"""
import sys,time,json,copy; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parent)]
from whole import *; from tiny import tiny
A_,N_,D_=6,4,6
def days(s,sc,u,v,M,k=2,n=2):
    for t in range(k+n): w=v if sc=='changed' and t<k else u; ep=([(0,N_,v)] if t<k else [])+[(c,N_,w) for c in M]; r=np.random.default_rng([s,t]); yield [ep[i] for i in r.permutation(len(ep))]
def life(s,ways=('changed','exception','never lets go','no chance changed','no chance exception')):
    t0=time.time(); e,v,u,z,M,O=tiny(s,A_,N_,A_//2-1); born=lambda **k: Whole(A_,N_+1,D_,s+1,**k).live(e,12).live([],4); m0=born(); m1=born(flush=99) if 'no chance changed' in ways else None; o=dict(seed=s,v=v,u=u,M=M,base=float(np.mean([m0.ask(a,g)==y for a,g,y in e])),base1=float(np.mean([m1.ask(a,g)==y for a,g,y in e])) if m1 else None)
    for w in ways:
        m=copy.deepcopy(m1 if 'chance' in w else m0); m.r=np.random.default_rng([s,len(w)]); m.film=[]; m.log=[]; sc='exception' if 'exception' in w else 'changed'; rel=w!='never lets go'; i=(0,N_)
        for t,ep in enumerate(days(s,sc,u,v,M)):
            if t==2: o[w+' before']=(float(m.c[i].max()),m.ask(*i))
            m.live(ep,1,rel,i).live([],3,rel,i)
        o[w]=m.ask(*i); o[w+' right']=o[w]==(v if sc=='exception' else u); o[w+' film']=m.film; o[w+' end']=float(m.c[i].max()); o[w+' n']=dict(m.n); o[w+' mates']=[m.ask(c,N_) for c in M]
        L=m.log; P=np.exp([q['b']-q['b'].max() for q in L]); P/=P.sum(1,keepdims=True); E=np.array([q['y'] for q in L])-P; S=np.array([q['e']/q['z'] for q in L]); o[w+' err']=[float(abs(S-E).mean()),float(abs(S-E).max()),float(np.mean([q['z'] for q in L]))]
    o['seconds']=time.time()-t0; o['pulses']=m0.pulses; return o
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3]); out=Path(sys.argv[3]) if len(sys.argv)>3 else None; from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for f in as_completed([ex.submit(life,s) for s in range(a,b)]):
            o=f.result(); print(o['seed'],'base %.2f'%o['base'],*[f"| {w}: {'맞음' if o[w+' right'] else '틀림'} 접점 {o[w+' before'][0]:.2f}->{o[w+' end']:.2f}" for w in ('changed','exception','never lets go','no chance changed','no chance exception')],'| e err %.3f'%o['changed err'][0],'%.0fs'%o['seconds'],flush=True)
            if out: out.open('a').write(json.dumps(o)+'\n')
