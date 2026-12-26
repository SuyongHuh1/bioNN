from oscillate import *
from bench21 import task,calibrate,timing,measure,report,ProcessPoolExecutor,tagged
from itertools import product

def sync():
    for linked in (False,True):
        counts=[0]*3
        for v in product(range(4),repeat=3):
            x=oscillator(v,64,coupled=linked)
            for i in range(3):
                counts[i]+=all(x[t][i]==(t-i)%4 for t in range(i,64))
            if linked:assert all(x[t][2]==x[t-1][1]==x[t-2][0] for t in range(2,64))
        print('coupled',linked,'locked out of 64',counts)

def run(seed):
    rows=task(seed,'random')
    mask=calibrate(1024,seed+10000)
    out=[]
    for gap in [10,14,'jitter']:
        starts=timing(128,seed+123,gap)
        s=signals(rows,starts)
        for arm in ['plain','linked','free','random','skip','path','wrong','noB','noY']:
            if arm in ('plain','linked','free','random','skip'):
                jobs=downstream(s,mask,seed,arm)
            else:
                jobs=upstream(rows,starts,mask,seed,arm)
            if arm=='path' and all(ds==(7,21) for ds in mask):
                assert jobs==tagged(rows,starts)
            out.append(measure(seed,gap,arm,rows,starts,mask,jobs,0,0,(7,21)))
    return out

if __name__=='__main__':
    sync()
    with ProcessPoolExecutor(4) as pool:report(list(pool.map(run,range(507000,507064))),'raw')
