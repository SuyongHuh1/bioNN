"""Cues whose answers differ but change together. Eight threes of cues; in every situation each three has its own hidden history. Nobody is told the threes.
In a situation where no change has ever been seen, S turns to a new answer, E confirms or denies it, P stays silent. P must follow only if it used to change together with S."""
import numpy as np
MASK={'S':[0,0,1,1,6,6,7,7],'n':list(range(8))}
def masks(kind):      # bits S,E,P = 1,2,4. direct pairs change together 3/4 of the time, others 1/2
    if kind=='none': return np.arange(8)
    m=np.array([0,0,1,3,4,6,7,7])      # bit 1 (value 2) in the middle
    if kind=='E': return m
    return np.array([(x&4)|((x&1)<<1)|((x>>1)&1) for x in m])      # S in the middle
KINDS=['S','S','S','E','E','E','none','none']
def make(seed,G=16,frames=513,law='both'):
    r=np.random.default_rng(seed); T=len(KINDS); A=3*T; cue=r.permutation(A).reshape(T,3); ev=[]
    val=np.array([[r.permutation(4)[:2] for _ in range(G)] for _ in range(A)])
    streams=[]
    for g in range(G):
        rows=[]
        for t,k in enumerate(KINDS):
            st=np.concatenate([[0],np.bitwise_xor.accumulate(r.choice(masks(k),frames-1))]); f=np.arange(frames)
            if law in('both','skew','burst'): odd=f%2==1; f=np.where(odd,np.minimum(f-1+2*r.integers(0,2,frames),frames-1),f) if law=='both' else f
            p=np.ones(3)/3 if law!='skew' else r.permutation([.1,.3,.6]); who=r.choice(3,3*frames,p=p)
            if law=='burst':
                for i in range(1,len(who)):
                    if r.random()<.85: who[i]=who[i-1]
            w=np.repeat(st[f],3); rows.append([(cue[t,j],g,int(val[cue[t,j],g,(x>>j)&1])) for j,x in zip(who,w)])
        order=np.concatenate([r.permutation(T) for _ in range(3*frames)]); ix=[0]*T; z=[]
        for t in order: z.append(rows[t][ix[t]]); ix[t]+=1
        streams.append(z)
    return r,cue,streams
def interleave(r,streams):
    lab=r.permutation(np.repeat(np.arange(len(streams)),[len(s) for s in streams])); ix=[0]*len(streams); o=[]
    for g in lab: o.append(streams[g][ix[g]]); ix[g]+=1
    return o
def trials(r,cue,g):      # old answers differ inside a three; the new one is the same for all who take it
    T=len(cue); new=r.integers(0,4,T); old=np.array([[(new[t]+1+j)%4 for j in r.permutation(3)] for t in range(T)]); settle=[(cue[t,j],g,int(old[t,j])) for _ in range(4) for t in range(T) for j in range(3)]
    return new,old,[settle[i] for i in r.permutation(len(settle))]
