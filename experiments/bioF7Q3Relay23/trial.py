from trace23 import *
import statistics as st,csv
from concurrent.futures import ProcessPoolExecutor

def inputs(seed,kind,gap):
    rng=random.Random(seed)
    rows=[]
    times=[]
    if kind=='single':
        rows=task(seed,'random')
        times=timing(128,seed+123,gap)
    else:
        for i,t in enumerate(timing(64,seed+123,gap)):
            b,c=rng.sample(range(16),2)
            y,z=rng.sample(range(16),2)
            for d,x,r in [(7,b,y),(21,b if kind=='same' else c,z)]:
                rows.append((str(i),str(i%2),[(d,str(x)),(d+9,str(r))]))
                times.append(t)
    expected=defaultdict(list)
    for a,g,events in rows:expected[a,g].extend((t,l,x) for l,(t,x) in enumerate(events,1))
    return signals(rows,times),expected

def score(net,expected):
    exact=early=late=0
    for (a,g),e in expected.items():
        got=net.recall(a,g)
        exact+=got==e
        early+=got[:2]==e[:2]
        late+=[x for x in got if x[0]>=21]==e[2:] if len(e)==4 else got==e
    return [100*x/len(expected) for x in (exact,early,late)]

def run(seed):
    results=[]
    mask=calibrate(1024,seed+10000)
    for kind,gap in [('single','jitter'),('diff','jitter'),('same','jitter'),('diff',64),('same',64)]:
        s,expected=inputs(seed,kind,gap)
        jobs=downstream(s,mask,seed,'random')
        older=consume(s,mask,seed,'random')
        for mode in ['none','old','spike','commit','spike-axon','commit-axon']:
            for alpha in ([0] if mode in ('old','none') else [.25,.5,.75,1]):
                gate=Gate(s,mask,mode,alpha,seed+300000)
                m,c=train(older if mode=='old' else jobs,seed+100000,gate)
                if mode=='none':
                    ref,_=base_train(jobs,seed+100000,1)
                    assert m.edges==ref.edges and m.port==ref.port
                results.append([seed,kind,gap,mode,alpha,*score(m,expected),gate.drops,gate.fast,gate.late])
    return results

def report(out,name):
    with open(name+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed task gap mode alpha exact early late drops timely delayed'.split())
        for rows in out:w.writerows(rows)
    print('task gap mode alpha exact early late drops timely delayed')
    for col in zip(*out):
        print(*col[0][1:5],*[round(st.mean(x),4) for x in zip(*[row[5:] for row in col])])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:report(list(pool.map(run,range(509000,509064))),'main')
