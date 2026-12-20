"""Independent abstraction, Python 3 + NumPy. Run python memory_test.py.
Not a reproduction of the author's code. Seed-level metrics in results.csv.
Latency race under instantaneous lateral inhibition = first threshold crossing.
Symbols provide fixed pools. Each preceding symbol sends a frozen random current
to each candidate, weighted by its decaying trace. Learned parallel contacts
add current. No target-specific context ids or error feedback during recall.
"""
import numpy as np, csv, heapq
from collections import defaultdict
rows=[]
def log(test,variant,depth,seed,metric,value):
    rows.append((test,variant,depth,seed,metric,float(value)))
def memory(seed,k,n,repeat,mode='trace',logic=False):
    rng=np.random.default_rng(seed)
    if logic:
        # all 16 two-input Boolean maps, 4 input combinations each
        pairs=[(i,j) for i in range(16) for j in range(4)]
        X=[[i,32+j]+list(range(64,64+k))+[70+((i>>j)&1)] for i,j in pairs]
    else:
        a=rng.choice(1024,800,replace=False)
        X=[[int(i//32),32+int(i%32)]+list(range(64,64+k))+[70+int(rng.integers(16))] for i in a]
    proj=rng.random((86,86,n))
    W=defaultdict(lambda:defaultdict(int))
    def race(seq,training=False):
        prev=-1; path=[]
        for t,sym in enumerate(seq):
            old=seq[:t]
            if mode=='last':old=old[-1:]
            # Fixed sensory current + context. V starts at zero, threshold one.
            I=np.ones(n)
            for d,u in enumerate(reversed(old)):
                I+=.85**d*proj[sym,u]
            for j,w in W.get(prev,{}).items():
                if j//n==sym:I[j%n]+=.1*w
            dt=1/(I+rng.random(n)*.003)
            win=sym*n+int(dt.argmin())
            if training and prev>=0:W[prev][win]+=1
            prev=win;path.append(win)
        return path
    def test(seq):
        p=race(seq[:2]); predicted=[]
        for _ in seq[2:]:
            options=W.get(p[-1],{})
            if not options:return False
            q=max(options,key=lambda i:options[i]+rng.random()*.001)
            predicted.append(q//n);p.append(q)
        return predicted==seq[2:]
    name=f'{mode}_{n}cells_{repeat}passes'
    task='logic' if logic else 'sequence'
    cut=len(X)//2
    for block in [X[:cut],X[cut:]]:
        for _ in range(repeat):
            for s in block:race(s,True)
        if block[0]==X[0]:
            log(task,name,k,seed,'old_before',np.mean([test(s) for s in X[:cut]]))
    ok=[test(s) for s in X]
    log(task,name,k,seed,'old_after',np.mean(ok[:cut]))
    log(task,name,k,seed,'all',np.mean(ok))
    if logic:log(task,name,k,seed,'perfect_tables',np.all(np.reshape(ok,(16,4)),axis=1).sum())
    log(task,name,k,seed,'distinct_last',len(set(race(s[:-1])[-1] for s in X)))
def split(seed,k,mode):
    # Same sensory B sequence. Compare different vs identical required outcomes.
    rng=np.random.default_rng(seed)
    for different in (0,1):
        rng=np.random.default_rng(seed)  # paired initial states and noise
        proj=rng.random((k,2,32)); P=rng.random((k,32))
        W=np.zeros((k,2,32,32)); out=np.zeros((32,2))
        def run(x,train):
            prev=0
            for t in range(k):
                I=1+P[t]+(.85**t if mode=='trace' else int(t==0))*proj[t,x]+.1*W[t,x if t==0 else 0,prev]
                j=(1/(I+rng.random(32)*.003)).argmin()
                if train:W[t,x if t==0 else 0,prev,j]+=1
                prev=j
            if train:out[j,x*different]+=1
            return j
        def sep():return int(run(0,False)!=run(1,False))
        tag=mode+('_diff' if different else '_same')
        log('split',tag,k,seed,'before',sep())
        for _ in range(8):
            for x in (0,1):run(x,True)
        log('split',tag,k,seed,'after',sep())
        log('split',tag,k,seed,'recall',np.mean([np.argmax(out[run(x,False)]+rng.random(2)*.001)==x*different for x in (0,1)]))
def wave(edges,goal):
    # Reverse pulses on observed transitions. First event latches a pointer.
    incoming=defaultdict(list)
    for u,a,v in edges:incoming[v].append((u,a))
    Q=[(0,goal,-1,goal)];dist={};policy={}
    while Q:
        t,v,a,z=heapq.heappop(Q)
        if v in dist:continue
        dist[v]=t;policy[v]=(a,z)
        for u,b in incoming[v]:heapq.heappush(Q,(t+1,u,b,v))
    return dist,policy
def credit(seed,d):
    rng=np.random.default_rng(seed)
    # Distinct observable progress states. Interrupted prefix and successful suffix
    # start in different places. Wrong action transitions into a dead end.
    target=rng.integers(2,size=d)
    edges=[(i,int(target[i]),i+1) for i in range(d)]
    dead=[(i,int(1-target[i]),d+1) for i in range(d)]
    for label,graph in [('all',edges+dead),('success_only',edges[d//2:])]:
        dist,pi=wave(graph,d)
        log('chain',label,d,seed,'reachable',int(all(i in pi and pi[i][0]==target[i] for i in range(d))))
        if label=='all':assert dist[0]==d
    # Original delayed all-correct task, same cue sequence each trial.
    # At training end one forced correct demo after 128 failures. All trials
    # move one stage forward even after an error. No hidden success flag is observable.
    fail=rng.integers(2,size=(128,d));fail=fail[(fail!=target).any(axis=1)]
    for label,trials in [('all',list(fail)+[target]),('success_only',[target])]:
        G={(i,int(a[i]),i+1 if i<d-1 or np.array_equal(a,target) else d+1) for a in trials for i in range(d)}
        dist,pi=wave(G,d)
        choices=[{b for u,b,v in G if u==i and dist.get(v,d+5)==dist[i]-1} for i in range(d)]
        log('delayed',label,d,seed,'uniform_tie_success',np.prod([1/len(c) if a in c else 0 for a,c in zip(target,choices)]))
    # two histories, shared junction, goal via right only if history B
    for label,b in [('merged',1),('split',2)]:
        G=[(0,0,1),(1,0,3),(3,0,4),(5,0,b),(b,1,4)]
        dist,pi=wave(G,4)
        log('shortcut',label,d,seed,'valid_from_A',int(pi[1][0]==0))
if __name__=='__main__':
    for k in [1,2,3]:
        for s in range(10):
            for n,r,m in [(32,1,'trace'),(32,4,'trace'),(32,4,'last'),(1024,4,'trace')]:
                memory(s,k,n,r,m)
            memory(s,k,32,4,logic=True)
        for s in range(256):
            for m in ('trace','last'):split(s,k,m)
    for d in (8,12,20):
        for s in range(128):credit(s,d)
    with open('results.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['task','model','depth','seed','metric','value']);w.writerows(rows)
    grp=defaultdict(list)
    for t,v,k,s,m,x in rows:grp[t,v,k,m].append(x)
    for key,values in sorted(grp.items()):print(*key,np.mean(values),np.std(values))
