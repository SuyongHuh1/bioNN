"""Exploratory first relay with fixed local subpopulations, for two-event writes."""
from memory import Memory
import json

class Split(Memory):
    def __init__(self,width=4):
        super().__init__()
        self.width=width
        self.used={}
    def learn(self,a,g,events):
        (t,b),y=events
        # Index of existing cue contacts at the B population across all delays.
        # Competition favors a matching A contact, then a free pair, then first.
        pool=self.used.setdefault(b,[set() for _ in range(self.width)])
        k=next((i for i,w in enumerate(pool) if a in w),
               next((i for i,w in enumerate(pool) if not w),0))
        super().learn(a,g,[(t,json.dumps([b,k])),y])
        pool[k].add(a)
    def recall(self,*args,**kwargs):
        return [(t,l,json.loads(x)[0] if l==1 else x)
                for t,l,x in super().recall(*args,**kwargs)]
    @classmethod
    def load(cls,path,width=4):
        net=Memory.load(path)
        m=cls(width)
        m.edges=net.edges
        for (l,a,r),edges in m.edges.items():
            if l==0 and r==0:
                for d,(_,label,_) in edges:
                    b,k=json.loads(label)
                    m.used.setdefault(b,[set() for _ in range(width)])[k].add(a)
        return m

if __name__=='__main__':
    import random,statistics,tempfile
    from pathlib import Path
    def score(m,rows):
        return sum(m.recall(a,g)==[(t,l,s) for l,(t,s) in enumerate(e,1)] for a,g,e in rows)/len(rows)
    for different in (False,True):
        for n in (4,16,64,256):
            for width in (1,2,4,8):
                results=[]
                for seed in range(16):
                    rng=random.Random(seed)
                    rows=[]
                    for i in range(n):
                        b=str(rng.randrange(16)); phase=rng.randrange(2)
                        for g in range(2):
                            t=7+14*(g^phase)
                            rows.append((str(i),str(g),[(t,b),(t+9,str(i%16) if different else b)]))
                    m=Split(width)
                    for row in rows[:n]:m.learn(*row)
                    before=score(m,rows[:n])
                    with tempfile.TemporaryDirectory() as d:
                        path=Path(d)/'s';m.save(path);m=Split.load(path,width)
                    for row in rows[n:]:m.learn(*row)
                    if width==1:
                        ref=Memory()
                        for row in rows:ref.learn(*row)
                        assert all(m.recall(a,g)==ref.recall(a,g) for a,g,e in rows)
                    results.append((before,score(m,rows[:n]),score(m,rows[n:]),score(m,rows),sum(map(len,m.edges.values()))))
                print(int(different),2*n,width,*[round(statistics.mean(c),5) for c in zip(*results)])
