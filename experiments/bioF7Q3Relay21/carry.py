"""Source-side diagnostic only. Phase is supplied before signals are mixed."""
from bench21 import *

def lanes(rows,starts,mask,seed,mode):
    lanes=[{},{}]
    rng=random.Random(seed)
    for s,(a,g,((d,b),(e,y))) in zip(starts,rows):
        p=(s//2)%2
        if mode=='parity':p=s%2
        if mode=='coin':p=rng.randrange(2)
        for i,(t,x) in enumerate([(s,a),(s,g),(s+d,b),(s+e,y)]):
            channels=[p]
            if i==3 and mode=='dropY':channels=[0,1]
            if i==2 and mode=='dropB':channels=[0,1]
            if i==3 and mode=='randomY':channels=[rng.randrange(2)]
            if i>=2 and mode=='noise' and rng.random()<.05:channels=[1-p]
            for j in channels:lanes[j].setdefault(t,[set() for _ in range(4)])[i].add(x)
    jobs=sorted(job for ch in lanes for job in bind(ch,mask,seed)[0])
    return jobs

def test(seed):
    mask=calibrate(1024,seed+10000)
    rows=task(seed,'random')
    out=[]
    for gap in [14,'jitter']:
        starts=timing(128,seed+123,gap)
        for mode in ['plain','parity','coin','dropB','dropY','randomY','noise','carry']:
            jobs=bind(signals(rows,starts),mask,seed)[0] if mode=='plain' else lanes(rows,starts,mask,seed,mode)
            if mode=='carry' and all(x==(7,21) for x in mask):
                assert jobs==tagged(rows,starts)
            out.append(measure(seed,gap,mode,rows,starts,mask,jobs,0,0,(7,21)))
    return out

def learn(seed):
    return [[seed,*ds,gap,n,sum(x==ds for x in calibrate(n,seed,ds,gap))]
            for ds in [(7,21),(5,18)] for gap in ['jitter',10,14] for n in [128,512,1024]]

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        report(list(pool.map(test,range(504000,504064))),'carry')
        study=list(pool.map(learn,range(505000,505064)))
    with open('learn.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed d1 d2 gap n recovered'.split())
        for rows in study:w.writerows(rows)
    for col in zip(*study):
        print(*col[0][1:5],round(st.mean(x[-1] for x in col),3))
