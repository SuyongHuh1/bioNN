"""Optional differential test against the adjacent Relay24 checkout."""
import sys
from pathlib import Path
from q3core import Core
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay24'))
from test24 import task24,emit,Front,timing,calibrate,train,downstream
from concurrent.futures import ProcessPoolExecutor

def test(seed):
    data=task24(seed)
    delays=calibrate(1024,seed+10000)
    times=timing(84,seed+123)
    totals=[]
    for mode,arm in [('raw','A'),('controlled','E')]:
        gate=Front(arm,delays[0],seed+300000)
        moved=[gate.pulse(t) for t in times]
        s=emit(data,moved)[0]
        ref,c=train(downstream(s,delays,seed,'random'),seed+100000,1)
        new=Core(delays,mode,seed)
        inputs={t:(a,g) for t,(_,a,g,_) in zip(times,data)}
        grants=[]
        for t in range(max(s)+1):
            a,g=inputs.get(t,([],[]))
            b,y=s.get(t,[[],[],[],[]])[2:]
            if new.step(a,g,sorted(b),sorted(y)):
                grants.append(t)
        new.flush()
        assert moved==grants
        assert ref.port=={p:v['b'] for p,v in new.cells.items()}
        assert sum(map(len,ref.edges.values()))==new.summary()['edges']
        for p,v in new.cells.items():
            for rail in (0,1):
                u=(1,str(p),rail)
                for d,a in v['a']:assert (d,u) in ref.edges[0,a,0]
                for d,g in v['g'].items():assert (d,u) in ref.edges[0,g,1]
                assert ref.edges[u]=={(9,(2,v['y'],k)) for k in (0,1)}
        good=0
        for _,a,g,paths in data:
            got=new.recall(a,g)
            assert ref.recall(a,g)==got,(mode,seed,a,got,ref.recall(a,g))
            good+=got==[e for d,b,y in paths for e in [(d,1,b),(d+9,2,y)]]
        totals.append(good)
    return totals
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        results=list(pool.map(test,range(512000,512064)))
    print('raw controlled',*[sum(x) for x in zip(*results)],'out of',64*84)
