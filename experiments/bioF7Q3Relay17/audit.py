from run import task,check,Relay
from trace import Trace
from collections import Counter
import statistics as st
import csv

def audit(start,n):
    rows=[]
    for seed in range(start,start+n):
        data=task(seed,'random')
        ref=Relay('future',seed+100000)
        trials=[Trace(rule,seed+100000) for rule in ('future','blind','no_guard')]
        load=Counter(e[0][1] for a,g,e in data)
        reject=Counter()
        for i,row in enumerate(data):
            if i==64:
                for m in [ref]+trials:m.rng.seed(seed+200000)
            ok=ref.learn(*row)
            if not ok:reject[row[2][0][1]]+=1
            for m in trials:m.learn(*row)
        assert ref.edges==trials[0].edges
        assert all(load[b]>8 for b in reject)
        results=check(ref,data)
        assert sum(results)+sum(reject.values())==128
        failures=[ref.recall(a,g) for (a,g,e),correct in zip(data,results) if not correct]
        assert not any(failures)
        rows.append([seed,sum(results),sum(results[:64]),sum(results[64:]),
                     sum(reject.values()),sum(max(v-8,0) for v in load.values()),
                     *[sum(check(m,data)) for m in trials[1:]]])
    with open(f'audit{start}.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed total old new rejected overload blind no_guard'.split())
        w.writerows(rows)
    p=[r[1]/1.28 for r in rows]
    print(start,n,'mean sd min max pass90',*[round(x,4) for x in
        (st.mean(p),st.stdev(p),min(p),max(p),sum(x>=90 for x in p))])
    print('old new rejected overload blind no_guard',*[round(st.mean(c)/scale,4)
        for c,scale in zip(list(zip(*rows))[2:],(.64,.64,1,1,1.28,1.28))])
    if start==494000:
        with open('main.csv') as f:
            assert [int(r['total']) for r in csv.DictReader(f) if r['mode']=='random' and r['rule']=='future']==[r[1] for r in rows]

if __name__=='__main__':
    audit(494000,32)
    audit(495000,128)
