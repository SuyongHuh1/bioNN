"""Relay20 scheduler adapted to emit actual A-contact potentiation signals."""
from pathlib import Path
import sys,random,copy
from collections import Counter,defaultdict
from heapq import heappush,heappop
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay22'))
from used import consume,downstream,signals,calibrate,task,timing
from stream import Race,Memory,Pending,train as base_train

class Gate:
    def __init__(self,pulses,mask,mode,alpha,seed):
        self.mode,self.alpha=mode,alpha
        self.history=defaultdict(dict)
        self.rng=random.Random(seed)
        self.drops=self.late=self.fast=0
        if mode.startswith('spike'):
            for t,(_,_,bs,_) in sorted(pulses.items()):
                for b in sorted(bs):
                    for d in mask[int(b)]:
                        if t-d in pulses:
                            for a in pulses[t-d][0]:
                                self.history[self.key(t-d,a,b)][t,b]=t

    def key(self,s,a,b):
        return (s,a,'*' if self.mode.endswith('axon') else b)

    def commit(self,start,end,a,g,d,b,original):
        s=original-9-d
        if d==7:
            self.late+=int(end>s+21)
            self.fast+=int(end<=s+21)
        if self.mode.startswith('commit'):
            self.history[self.key(s,a,b)].setdefault((original-9,b),end)

    def allow(self,t,row):
        a,g,((d,b),_)=row
        if not self.alpha:return True
        incoming=t-9
        h=self.history.get(self.key(incoming-d,a,b),{})
        # Only earlier B events. Later feedback cannot retract a captured trace.
        n=sum(prev<incoming and when<=incoming for (prev,_),when in h.items())
        if not n:return True
        ok=self.rng.random()<(1-self.alpha)**n
        self.drops+=int(not ok)
        return ok
def train(jobs,seed,gate,retries=1):
    m=Race(seed=seed)
    m.slots,m.retries=16,2
    last=[-1]*128
    heap=[]
    counts=Counter()
    def drain(until):
        while heap and heap[0][0]<=until:
            end=heap[0][0]
            group=[]
            while heap and heap[0][0]==end:
                group.append(heappop(heap))
            hits=Counter(p for _,_,_,ps,_,_,_ in group for p in ps)
            retry=[]
            for _,_,start,ps,(a,g,events),left,original in group:
                committed=False
                (d,b),target=events
                for p in ps:
                    if last[p]>start or hits[p]>1:
                        counts['cancel']+=1
                        continue
                    assert m.port.get(p,b)==b
                    m.port[p]=b
                    fresh=(d,(1,str(p),0)) not in m.edges.get((0,a,0),())
                    Memory.learn(m,a,g,[(d,str(p)),target])
                    if fresh:gate.commit(start,end,a,g,d,b,original)
                    last[p]=end
                    committed=True
                if ps and not committed and left:
                    retry.append(((a,g,events),left-1,original))
            for row,left,original in retry:
                counts['retry']+=1
                launch(end,row,left,original)
    def launch(start,row,left,original):
        counts['requests']+=1
        counts['overlap']+=bool(heap)
        counts['peak']=max(counts['peak'],len(heap)+1)
        z=copy.copy(m)
        z.log=[]
        z.port=m.port.copy()
        z.edges=Pending(m.edges)
        z.learn(*row)
        n,elapsed=z.log[0]
        ps=[int(u[1]) for u in z.edges if u[0]==1 and u[2]==0]
        assert len(ps)==n
        counts['empty']+=not n
        heappush(heap,(start+elapsed+1,counts['requests'],start,ps,row,left,original))
    previous=-1
    for start,row in jobs:
        assert start>=previous
        previous=start
        drain(start)
        if gate.allow(start,row):launch(start,row,retries,start)
    drain(float('inf'))
    return m,counts
