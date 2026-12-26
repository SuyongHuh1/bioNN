import csv,random,statistics,tempfile
from pathlib import Path
from relay import Relay

def task(seed,mode):
    rng=random.Random(seed)
    bs=[i%16 for i in range(64)]
    if mode=='balanced':rng.shuffle(bs)
    else:bs=[rng.randrange(16) for i in range(64)]
    rows=[]
    for i,b in enumerate(bs):
        phase=rng.randrange(2)
        ys=rng.sample(range(16),2)
        for g in (0,1):
            t=7+14*(phase^g)
            rows.append((str(i),str(g),[(t,str(b)),(t+9,str(ys[g]))]))
    if mode=='contexts':rows=rows[::2]+rows[1::2]
    return rows

def check(m,rows):
    return [m.recall(a,g)==[(t,l,x) for l,(t,x) in enumerate(e,1)] for a,g,e in rows]

def trial(cls,seed,mode,rule):
    rows=task(seed,mode)
    m=cls(rule,seed+100000)
    rejected=sum(not m.learn(*r) for r in rows[:64])
    before=check(m,rows[:64])
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'net.json'
        m.save(p)
        m=cls.load(p,rule,seed+200000)
        assert check(m,rows[:64])==before
    rejected+=sum(not m.learn(*r) for r in rows[64:])
    after=check(m,rows)
    assert not m.recall(None,'0') and not m.recall(None,'1')
    assert all(not m.recall(str(i),None) for i in range(64))
    assert all(not m.recall(a,g,blocked={1}) for a,g,_ in rows)
    return [sum(before),sum(after[:64]),sum(after[64:]),sum(after),
            sum(u and v for u,v in zip(before,after)),rejected,
            sum(len(e) for e in m.edges.values())]

def run(cls,rules,path,start=494000):
    with open(path,'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('mode rule seed before old new total kept rejected edges'.split())
        for mode in ('random','balanced','contexts'):
            for rule in rules:
                data=[trial(cls,i,mode,rule) for i in range(start,start+32)]
                for i,row in enumerate(data):w.writerow([mode,rule,start+i,*row])
                b,o,n,t,k,r,e=map(statistics.mean,zip(*data))
                print(mode,rule,*[round(x,3) for x in
                      [100*b/64,100*o/64,100*n/64,100*t/128,100*k/b if b else 0,r,e]],flush=True)

if __name__=='__main__':run(Relay,['A','random','free','future'],'main.csv')
