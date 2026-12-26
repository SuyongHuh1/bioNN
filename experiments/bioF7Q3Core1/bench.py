"""Self-contained stress tests; no imports from previous experiments."""
import csv
import random
import statistics as st
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from demo import present
from q3core import Core,Calibration


def fit(seed):
    rng=random.Random(seed+10000)
    clock=random.Random(seed+110000)
    events={}
    t=0
    for i in range(1024):
        d=rng.choice((7,21))
        rng.randrange(2)
        b=rng.randrange(16)
        rng.randrange(16)
        events.setdefault(t,[False,[]])[0]=True
        events.setdefault(t+d,[False,[]])[1].append(b)
        t+=clock.randint(4,19)
    cal=Calibration()
    for i in range(max(events)+1):
        cal.step(*events.get(i,[False,[]]))
    return cal.finish(seed+210000)


def correct(net,row):
    a,g,paths=row
    truth=[e for d,b,y in paths for e in [(d,1,str(b)),(d+9,2,str(y))]]
    return net.recall(a,g)==truth


def stress(seed):
    mask=fit(seed)
    r=random.Random(seed)
    data=[]
    for half in range(2):
        kinds=['single']*21+['diff']*(10+half)+['same']*(11-half)
        r.shuffle(kinds)
        for k in kinds:
            a,g=str(len(data)),r.randrange(2)
            b,c=r.sample(range(16),2)
            y,z=r.sample(range(16),2)
            paths=[(7,b,y),(21,b if k=='same' else c,z)]
            data.append((a,g,paths if k!='single' else [r.choice(paths)]))
    out=[]
    clock=random.Random(seed+123)
    gaps=[clock.randint(4,19) for _ in data]
    for mode in ['raw','controlled']:
        for noise,alphabet in [(0,84),(1,84),(2,84),(4,84),(0,42),(0,21)]:
            jitter=random.Random(seed+333)
            rows=[(int(a)%alphabet,g,path) for a,g,path in data]
            net=Core(mask,mode,seed)
            present(net,rows,gaps,lambda:jitter.randint(-noise,noise))
            ok=[correct(net,row) for row in rows]
            out.append([seed,mode,noise,alphabet,sum(ok),sum(ok[:42]),sum(ok[42:]),net.summary()['edges']])
    return out


def boolean(seed):
    together=Core([7,21],'controlled',seed)
    allrows=[]
    independent=0
    for f in range(16):
        net=Core([7,21],'controlled',seed+f)
        rows=[(x,g,[(7,0,(f>>(2*x+g))&1)]) for x in (0,1) for g in (0,1)]
        present(net,rows,[64]*4)
        independent+=all(correct(net,row) for row in rows)
        allrows.extend([(2*f+x,g,path) for x,g,path in rows])
    present(together,allrows,[64]*64)
    joint=sum(all(correct(together,row) for row in allrows[i:i+4]) for i in range(0,64,4))
    return [seed,independent,joint]


def capacity(seed):
    # Same repeated common B. Cascades use physical pair identity as the next
    # cue, never the original A,g after the first stage. No target on read.
    r=random.Random(seed)
    pairs=r.sample(range(1600),1200)
    rows=[(x//40,x%40,r.randrange(16)) for x in pairs]
    out=[]
    for width,depth in [(8,1),(8,2),(8,3),(32,1),(128,1)]:
        nets=[Core([7,21],'controlled',seed+i,width) for i in range(depth)]

        def route(net,a,g,stage):
            spikes=net.spikes(a,g)
            if len(spikes)!=1 or spikes[0][2]!=str(stage):
                return None
            return spikes[0]

        def learn(batch):
            inputs=batch
            for i,m in enumerate(nets):
                samples=[(a,g,[(7,i,y if i==depth-1 else i+1)]) for a,g,y in inputs]
                present(m,samples,[64]*len(samples))
                if i<depth-1:
                    inputs=[(s[1],0,y) for a,g,y in inputs
                            if (s:=route(m,a,g,i)) and s[3]==str(i+1)]

        def recall(sample):
            a,g,y=sample
            for i,m in enumerate(nets):
                s=route(m,a,g,i)
                if not s or s[0]!=7 or s[3]!=str(y if i==depth-1 else i+1):
                    return False
                a,g=s[1],0
            return True

        learn(rows[:800])
        before=[recall(row) for row in rows[:800]]
        with TemporaryDirectory() as tmp:
            for i,m in enumerate(nets):
                f=Path(tmp)/str(i)
                m.save(f)
                nets[i]=Core.load(f)
        assert before==[recall(row) for row in rows[:800]]
        learn(rows[800:])
        after=[recall(row) for row in rows]
        out.append([seed,width,depth,sum(before),sum(after[:800]),sum(after[800:]),
                    sum(x and y for x,y in zip(before,after)),len(nets[-1].cells),
                    sum(m.summary()['edges'] for m in nets)])
    return out


def dump(path,header,data,keys):
    with open(path+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for rows in data:w.writerows(rows)
    print(path,header)
    for col in zip(*data):
        print(*col[0][1:keys],*[round(st.mean(x),4) for x in list(zip(*col))[keys:]])


if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        dump('stress','seed mode jitter alphabet correct old new edges',
             list(pool.map(stress,range(514000,514032))),4)
        dump('boolean','seed independent joint',[[boolean(s)] for s in range(515000,515016)],1)
        dump('capacity','seed width depth before old new kept states edges',
             list(pool.map(capacity,range(515000,515016))),3)
