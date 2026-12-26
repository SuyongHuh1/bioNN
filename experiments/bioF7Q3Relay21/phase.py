"""Local lag counts and relative phases. No episode IDs in the learner."""
from pathlib import Path
import sys,random
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay20'))
from stream import signals,task,train,check,tagged,requests
DELAYS=tuple(range(1,27))

def observe(pulses):
    past=set()
    for t,(aa,gg,bb,yy) in sorted(pulses.items()):
        if aa and gg:past.add(t)
        if bb:yield t,bb,[d for d in DELAYS if t-d in past]
        past={s for s in past if s>t-26}

def fit(pulses,seed):
    count=[Counter() for _ in range(16)]
    for t,bb,ds in observe(pulses):
        for b in bb:count[int(b)].update(ds)
    rng=random.Random(seed)
    return [tuple(sorted(sorted(DELAYS,key=lambda d:(-c[d],rng.random()))[:2]))
            for c in count]

def phases(active,rng):
    # Each local maximum fires immediately, its direct neighbors wait.
    noise={int(b):rng.random() for b in sorted(active)}
    early={i for i,v in noise.items() if v>max(noise.get((i+1)%16,-1),noise.get((i-1)%16,-1))}
    return {str(i):int(any((i+d)%16 in early for d in [-1,1])) for i in noise}

def bind(pulses,mask,seed,refractory=False,mode='none'):
    rng=random.Random(seed)
    control=random.Random(seed+1)
    last={}
    trace={}
    past={}
    shifted=0
    lost=0
    jobs=[]
    for t,(aa,gg,bb,yy) in sorted(pulses.items()):
        if aa and gg:past[t]=(aa,gg)
        if bb:
            active=sorted(b for b in bb if not refractory or t-last.get(b,-100)>2)
            lost+=len(bb)-len(active)
            for b in active:last[b]=t
            ph=phases(active,rng)
            shifted+=sum(ph.values())
            trace[t]=[(a,g,d,b,ph[b]) for d in DELAYS if t-d in past
                      for a in sorted(past[t-d][0]) for g in sorted(past[t-d][1])
                      for b in active if d in mask[int(b)]]
        out=phases(yy,rng)
        if mode=='shuffle':
            values=list(out.values())
            control.shuffle(values)
            out=dict(zip(out,values))
        for a,g,d,b,p in trace.get(t-9,()):
            for y in sorted(yy):
                if mode=='none' or out[y]==p:
                    jobs.append((t,(a,g,[(d,b),(d+9,y)])))
        past={i:x for i,x in past.items() if i>t-26}
        trace={i:x for i,x in trace.items() if i>t-9}
    return jobs,shifted,lost

def timing(n,seed,gap='jitter'):
    rng=random.Random(seed)
    s=[0]
    for _ in range(n-1):s.append(s[-1]+(rng.randint(4,19) if gap=='jitter' else gap))
    return s

def calibrate(n,seed,delays=(7,21),gap='jitter'):
    rng=random.Random(seed)
    rows=[]
    for i in range(n):
        d=rng.choice(delays)
        rows.append(('train'+str(i),str(rng.randrange(2)),[(d,str(rng.randrange(16))),(d+9,str(rng.randrange(16)))]))
    return fit(signals(rows,timing(n,seed+100000,gap)),seed+200000)
