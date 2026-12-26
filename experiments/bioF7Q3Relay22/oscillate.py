"""Integrate-and-fire chain, unlabelled binding and a separate upstream test."""
from pathlib import Path
import random,sys
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay21'))
from phase import signals,bind

def oscillator(v,n,period=4,coupled=True,stim=True):
    v=list(v)
    last=[False]*3
    states=[]
    for t in range(n):
        spikes=[]
        for i in range(3):
            v[i]+=1
            drive=(i==0 and stim and t==0) or (i>0 and coupled and last[i-1])
            fire=drive or v[i]>=period
            if fire:v[i]=0
            spikes.append(fire)
        states.append(tuple(v))
        last=spikes
    return states

def clock(seed,n,period=4,coupled=True):
    r=random.Random(seed)
    return oscillator([r.randrange(period) for _ in range(3)],n,period,coupled)

def split(active,phase,order,randomize,rng):
    # A local two-lane arbiter with fixed contact preference.
    if len(active)<2:return {x:{0,1} for x in active}
    names=sorted(active,key=order.__getitem__)
    if randomize:phase=rng.randrange(2)
    return {x:{(k+phase)%2} for k,x in enumerate(names)}

def downstream(s,mask,seed,mode):
    # Only observable pulse sets enter this function.
    if mode=='plain':return bind(s,mask,seed)[0]
    rng=random.Random(seed+1)
    ranks=[{str(i):rng.random() for i in range(16)} for _ in range(2)]
    state=clock(seed,max(s)+1,coupled=mode!='free')
    past={}
    traces={}
    jobs=[]
    for t,(aa,gg,bb,yy) in sorted(s.items()):
        if aa and gg:past[t]=(aa,gg,state[t][0]//2)
        if bb:
            sources=[(a,g,d,p) for d in range(1,27) if t-d in past
                     for x,z,p in [past[t-d]] for a in sorted(x) for g in sorted(z)]
            ports=split(bb,state[t][1]//2,ranks[0],mode=='random',rng)
            if mode=='skip':
                sources=[x for x in sources if any(x[2] in mask[int(b)] for b in bb)]
                if len(sources)>1 or len(bb)>1:sources=[]
            traces[t]=[(a,g,d,b,p) for a,g,d,p in sources for b in sorted(bb)
                       if d in mask[int(b)] and (p in ports[b] or mode=='skip')]
        dest=split(yy,state[t][2]//2,ranks[1],mode=='random',rng)
        for a,g,d,b,p in traces.get(t-9,()):
            for y in sorted(yy):
                if mode=='skip' and len(yy)!=1:continue
                if mode=='skip' or p in dest[y]:jobs.append((t,(a,g,[(d,b),(d+9,y)])))
        past={i:x for i,x in past.items() if i>t-26}
        traces={i:x for i,x in traces.items() if i>t-9}
    return jobs

def upstream(rows,starts,mask,seed,mode):
    # Environment schedules its own sensory path, retaining physical lane.
    # The memory sees only the two lane pulse streams.
    period=2 if mode=='wrong' else 4
    state=clock(seed,max(starts)+1,period)
    streams=[defaultdict(lambda:[set() for _ in range(4)]) for _ in range(2)]
    for t,(a,g,((d,b),(e,y))) in zip(starts,rows):
        line=int(state[t][0]>=period//2)
        streams[line][t][0].add(a)
        streams[line][t][1].add(g)
        for out in range(2) if mode=='noB' else (line,):
            streams[out][t+d][2].add(b)
        for out in range(2) if mode=='noY' else (line,):
            streams[out][t+e][3].add(y)
    return sorted(job for lane in streams for job in bind(lane,mask,seed)[0])
