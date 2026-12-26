"""Relay19 event scheduler. Only the tagged diagnostic consumes episode rows."""
from pathlib import Path
from collections import defaultdict,Counter
from heapq import heappush,heappop
import sys,copy
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay19'))
from experiment import Race,task,check
from memory import Memory

class Pending(defaultdict):
    # Race reads the committed contacts with get. Memory.learn adds to
    # separate sets via indexing. No proposal sees an uncommitted contact.
    def __init__(self,base):
        super().__init__(set)
        self.base=base
    def get(self,key,default=None):
        return self.base.get(key,default)

def signals(rows,starts):
    pulses=defaultdict(lambda:[set() for _ in range(4)])
    for start,(a,g,((d,b),(end,y))) in zip(starts,rows):
        pulses[start][0].add(a)
        pulses[start][1].add(g)
        pulses[start+d][2].add(b)
        pulses[start+end][3].add(y)
    return pulses

def requests(pulses,delays):
    past={}
    traces={}
    for t,(aa,gg,bb,yy) in sorted(pulses.items()):
        if aa and gg:past[t]=(aa,gg)
        if bb:
            traces[t]=[(a,g,d,b) for d in delays if t-d in past
                       for a in sorted(past[t-d][0]) for g in sorted(past[t-d][1])
                       for b in sorted(bb)]
        for a,g,d,b in traces.get(t-9,()):
            for y in sorted(yy):yield t,(a,g,[(d,b),(d+9,y)])
        past={i:x for i,x in past.items() if i>t-26}
        traces={i:x for i,x in traces.items() if i>t-9}

def tagged(rows,starts):
    return sorted((s+row[2][1][0],row) for s,row in zip(starts,rows))

def train(jobs,seed,retries=0):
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
            hits=Counter(p for _,_,_,ps,_,_ in group for p in ps)
            retry=[]
            for _,_,start,ps,(a,g,events),left in group:
                committed=False
                (d,b),target=events
                for p in ps:
                    if last[p]>start or hits[p]>1:
                        counts['cancel']+=1
                        continue
                    assert m.port.get(p,b)==b
                    m.port[p]=b
                    Memory.learn(m,a,g,[(d,str(p)),target])
                    last[p]=end
                    committed=True
                if ps and not committed and left:
                    retry.append(((a,g,events),left-1))
            for row,left in retry:
                counts['retry']+=1
                launch(end,row,left)
    def launch(start,row,left):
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
        heappush(heap,(start+elapsed+1,counts['requests'],start,ps,row,left))
    previous=-1
    for start,row in jobs:
        assert start>=previous
        previous=start
        drain(start)
        launch(start,row,retries)
    drain(float('inf'))
    return m,counts
