"""Exploratory one-use input traces. No source metadata."""
from test22 import *

def consume(s,mask,seed,collision):
    # Start times address delay taps, not a supplied episode index.
    # Each cue can explain one B. If two possible cues and one observed
    # event remain, the older cue's window closes first.
    remaining={}
    pending={}
    out=[]
    arb={}
    if collision!='abstain':
        for t,row in downstream(s,mask,seed,collision):
            arb.setdefault(t,[]).append(row)
    for t,(aa,gg,bb,yy) in sorted(s.items()):
        if aa and gg:remaining[t]=(aa,gg)
        if bb:pending[t+9]=bb
        if t in pending and yy:
            bs=pending.pop(t)
            starts=sorted(i for i in remaining if any(t-9-i in mask[int(b)] for b in bs))
            if starts:
                if len(bs)==len(yy)==1:
                    i=starts[0]
                    d=t-9-i
                    aa0,gg0=remaining.pop(i)
                    for a in sorted(aa0):
                        for g in sorted(gg0):
                            out.append((t,(a,g,[(d,next(iter(bs))),(d+9,next(iter(yy)))])))
                else:
                    # B or Y multiplicity implies simultaneous paths.
                    for i in starts:remaining.pop(i)
                    if collision!='abstain':
                        for row in arb.get(t,[]):
                            if t-9-row[2][0][0] in starts:out.append((t,row))
        remaining={i:x for i,x in remaining.items() if i+35>t}
    return out

def extra(seed):
    data=task(seed,'random')
    mask=calibrate(1024,seed+10000)
    out=[]
    for gap in ['jitter',14]:
        starts=timing(128,seed+123,gap)
        s=signals(data,starts)
        for arm in ['linked','random','used-abstain','used-linked','used-random']:
            if arm.startswith('used-'):jobs=consume(s,mask,seed,arm[5:])
            else:jobs=downstream(s,mask,seed,arm)
            out.append(measure(seed,gap,arm,data,starts,mask,jobs,0,0,(7,21)))
    return out

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:report(list(pool.map(extra,range(508000,508064))),'extra')
