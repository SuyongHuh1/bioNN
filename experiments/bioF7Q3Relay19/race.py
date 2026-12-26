"""Relay19 write dynamics. Queue jumps across silent microticks."""
from pathlib import Path
import sys
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay18'))
from ring import Ring,Memory

class Race(Ring):
    slots=64
    lag=1
    feedback=True
    retries=0

    def learn(self,a,g,events):
        (d,b),(end,y)=events
        if g not in ('0','1') or end-d!=9 or not 1<=d<=26 or b!=str(int(b)) or not 0<=int(b)<16:
            raise ValueError('invalid timing, context or port')
        k=self.slots
        other=self.edges.get((0,str(1-int(g)),1),())
        schedule=defaultdict(list)
        # Unit current, threshold 2k, active for 3k steps after Y.
        for dist,p in self.local[int(b)]:
            u=(1,str(p),0)
            occupied=p in self.port
            match=self.port.get(p)==b
            back=self.feedback and (9,(2,y,0)) in self.edges.get(u,())
            conflict=(d,u) in other
            v=self.rng.randrange(k)+k*(-dist+(3+dist)*match+3*back-5*occupied-5*conflict)
            tick=2*k-v
            if tick<=3*k:schedule[tick].append(p)
        # Inhibition travels on the stimulated B bus. Simultaneous spikes
        # cannot cancel each other. A pair fires at most once per write.
        inhibit_at=None
        spikes=[]
        for t in sorted(schedule):
            if inhibit_at is not None and t>=inhibit_at:break
            spikes.extend(schedule[t])
            if self.lag is not None and inhibit_at is None:inhibit_at=t+self.lag
        elapsed=min(schedule,default=3*k)
        # Optional post hoc test: an inhibitory pulse from a peer reaches
        # each tied cell before consolidation. Only such cells race again.
        if self.retries:
            if self.lag!=1:raise ValueError('retry requires unit delay')
            for _ in range(self.retries):
                if len(spikes)<2:break
                bins=defaultdict(list)
                for p in spikes:bins[self.rng.randrange(1,k+1)].append(p)
                for tick in sorted(bins):
                    spikes=bins[tick]
                    elapsed+=1+tick
                    break
        for p in spikes:
            assert self.port.get(p,b)==b
            Memory.learn(self,a,g,[(d,str(p)),(end,y)])
            self.port[p]=b
        if not hasattr(self,'log'):self.log=[]
        self.log.append((len(spikes),elapsed))
        return bool(spikes)

def decay(m,probes):
    # Count actual pre arrivals at postsynaptic spike times, including both rails.
    life={(u,d,v):3 for u,out in m.edges.items() for d,v in out}
    for _ in range(3):
        active=set()
        for a,g,_events in probes:
            q=defaultdict(lambda:defaultdict(set))
            def send(u,t):
                for d,v in m.edges.get(u,()):q[t+d][v].add((u,d,v))
            for u in m.cue(a,g):send(u,0)
            while q:
                t=min(q)
                for v,inputs in q.pop(t).items():
                    if len(inputs)>=2:
                        active.update(inputs)
                        send(v,t)
        for e in life:
            life[e]=3 if e in active else life[e]-1
            if not life[e]:
                u,d,v=e
                m.edges[u].remove((d,v))
    # Release only fully disconnected pairs.
    live={int(node[1]) for u,out in m.edges.items() for _,v in out for node in (u,v) if node[0]==1}
    m.port={p:b for p,b in m.port.items() if p in live}
