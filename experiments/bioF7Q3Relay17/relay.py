"""Two-event memory, Relay16 dynamics with local B population competition."""
from pathlib import Path
import sys, random, json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay16'))
from memory import Memory

class Relay(Memory):
    width=8
    def __init__(self,rule='future',seed=0):
        super().__init__()
        self.rule=rule
        self.rng=random.Random(seed)

    def learn(self,a,g,events):
        (d,b),(end,y)=events
        if g not in ('0','1') or end-d!=9 or not 1<=d<=26:
            raise ValueError('binary contexts, lag 1..26 and suffix 9 required')
        pool=[json.dumps([b,k]) for k in range(self.width)]
        self.rng.shuffle(pool)
        # Evaluate candidate contacts locally. The B stimulus leaves a trace
        # of arriving inputs until the subsequent Y stimulus. No episode index.
        def score(name):
            out=self.edges.get((1,name,0),())
            if self.rule=='random':return 1
            if self.rule=='A':
                if any(dst==(1,name,0) for lag,dst in self.edges.get((0,a,0),())):
                    return 3
                return 2 if not out else int(name==json.dumps([b,0]))
            if not out:return 1
            if self.rule=='free':return 0
            if self.rule!='future':raise ValueError(self.rule)
            if (9,(2,y,0)) not in out:return 0
            other=self.edges.get((0,str(1-int(g)),1),())
            return 0 if (d,(1,name,0)) in other else 2
        priority,name=max(((score(x),x) for x in pool),key=lambda z:z[0])
        if not priority:return False
        super().learn(a,g,[(d,name),(end,y)])
        return True

    def recall(self,*args,**kw):
        return [(t,l,json.loads(x)[0] if l==1 else x)
                for t,l,x in super().recall(*args,**kw)]

    @classmethod
    def load(cls,path,rule='future',seed=0):
        m=cls(rule,seed)
        m.edges=Memory.load(path).edges
        return m
