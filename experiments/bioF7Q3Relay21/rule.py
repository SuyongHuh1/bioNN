"""Check a source clock bit chosen from a calibrated common lag pair."""
from bench21 import *
from carry import lanes

def bit(pair):
    delta=pair[1]-pair[0]
    return delta & -delta

def alternative(seed):
    ds=(5,18)
    rows=[(a,g,[(d,b),(d+9,y)]) for a,g,((t,b),(_,y)) in task(seed,'random') for d in [ds[t==21]]]
    mask=calibrate(1024,seed+10000,ds)
    # A common clock is available here only if every group agrees.
    if len(set(mask))!=1:raise ValueError('no common calibration')
    step=bit(mask[0])
    out=[]
    for gap in [13,'jitter']:
        starts=timing(128,seed+123,gap)
        for mode in ['plain','carry','adaptive']:
            if mode=='plain':jobs=bind(signals(rows,starts),mask,seed)[0]
            elif mode=='carry':jobs=lanes(rows,starts,mask,seed,'carry')
            else:
                jobs=[]
                for ch in (0,1):
                    keep=[(r,s) for r,s in zip(rows,starts) if s//step%2==ch]
                    jobs+=bind(signals([r for r,s in keep],[s for r,s in keep]),mask,seed)[0]
                jobs.sort()
                assert jobs==tagged(rows,starts)
            out.append(measure(seed,gap,mode,rows,starts,mask,jobs,0,0,ds))
    return out

if __name__=='__main__':
    for d in range(1,26):
        step=bit((1,1+d))
        assert all(t//step%2!=(t+d)//step%2 for t in range(256))
    with ProcessPoolExecutor(4) as pool:
        report(list(pool.map(alternative,range(506000,506064))),'rule')
