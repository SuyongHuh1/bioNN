"""Causal trigger scheduler. The class never receives cue identity or outcomes."""
from collections import defaultdict,deque
import random

class Front:
    def __init__(self,arm,pair,seed):
        self.arm=arm
        self.delta=pair[1]-pair[0]
        self.recent=deque()
        self.rng=random.Random(seed)

    def pulse(self,t):
        h=self.recent
        while h and h[0]<t-max(5,self.delta):h.popleft()
        if h and t<=h[-1]:raise ValueError('overlapping pending triggers')
        if self.arm=='A':w=0
        elif self.arm=='B':w=1
        elif self.arm=='C':w=self.rng.randrange(2)
        elif self.arm=='D':w=min(2,max(0,h[-1]+6-t)) if h else 0
        elif self.arm=='E':
            w=0
            while t+w-self.delta in h:w+=1
        elif self.arm in ('F','G'):
            # Three staggered excitatory contacts. An earlier spike vetoes
            # subsequent candidates. Neighboring inputs are >=4 ticks apart.
            n=3 if self.arm=="F" else 4
            fired=[False]*n
            for k in range(n):
                late=t+k-self.delta in h
                refractory=k<2 and any(1<=t+k-p<=5 for p in h)
                fired[k]=int(not late and not refractory and not any(fired[:k]))
            if not any(fired):return None
            w=fired.index(1)
        else:raise ValueError('unknown controller')
        h.append(t+w)
        return t+w

def receive(pulses,front,pair):
    """Only observed, unlabelled channel sets. Resolve ties by oldest possible onset."""
    starts={}
    bw={}
    out=defaultdict(lambda:[set() for _ in range(4)])
    for t,(aa,gg,bb,yy) in sorted(pulses.items()):
        if aa and gg:
            release=front.pulse(t)
            if release is not None:
                starts[t]=release-t
                out[release][0].update(aa)
                out[release][1].update(gg)
        if bb:
            wait=next((starts[t-d] for d in reversed(pair) if t-d in starts),0)
            bw[t]=wait
            out[t+wait][2].update(bb)
        if yy:out[t+bw.get(t-9,0)][3].update(yy)
        starts={u:w for u,w in starts.items() if t-u<pair[1]}
        bw={u:w for u,w in bw.items() if t-u<9}
    return out
