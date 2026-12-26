"""Discrete threshold implementation for source trigger control.
Delay contacts counted independently, 1 input and 1 output wire per cell.
"""
from front import Front
from collections import defaultdict
import random

def layout(arm,delta):
    if arm=='A':return []
    if arm=='B':return [(1,())]
    if arm=='C':return [(0,()),(1,())]
    n={'D':3,'E':2,'F':3,'G':4}[arm]
    cells=[]
    for k in range(n):
        stop=set(range(1,k+1))
        if arm in 'DFG' and k<2:stop.update(range(1,6))
        if arm in 'EFG':stop.add(delta)
        cells.append((k,sorted(stop)))
    return cells

def circuit(times,arm,delta,seed):
    cells=layout(arm,delta)
    if not cells:return times
    rng=random.Random(seed)
    excit=defaultdict(set)
    inhib=defaultdict(set)
    inputs=set(times)
    spikes=[]
    for t in range(times[-1]+4):
        if t in inputs:
            coin=rng.randrange(2) if arm=='C' else None
            for j,(delay,_) in enumerate(cells):
                if coin is None or coin==j:excit[t+delay].add(j)
        fire=excit.pop(t,set())-inhib.pop(t,set())
        assert len(fire)<=1
        if fire:
            spikes.append(t)
            for j,(_,delays) in enumerate(cells):
                for d in delays:inhib[t+d].add(j)
    return spikes

def cost(arm,delta=14):
    cells=layout(arm,delta)
    n=len(cells)
    return n,2*n+n*sum(len(ds) for _,ds in cells)

if __name__=='__main__':
    from test24 import timing
    for arm in 'ABCDEFG':
        drops=0
        for seed in range(512000,512064):
            for gap in ['jitter',14,10]:
                times=timing(84,seed+123,gap)
                ctrl=Front(arm,(7,21),seed+300000)
                expected=[ctrl.pulse(t) for t in times]
                drops+=expected.count(None)
                assert circuit(times,arm,14,seed+300000)==[t for t in expected if t is not None]
        print(arm,'cells contacts',*cost(arm),'dropped',drops)
