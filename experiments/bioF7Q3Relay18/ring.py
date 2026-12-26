"""Fixed physical pairs. One static output port per occupied pair."""
from pathlib import Path
import sys,random,json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay16'))
from memory import Memory

class Ring(Memory):
    def __init__(self,width=8,radius=1,reuse=True,seed=0):
        super().__init__()
        if width<1 or radius not in (0,1,2):raise ValueError('geometry')
        self.width,self.radius,self.reuse=width,radius,reuse
        self.rng=random.Random(seed)
        self.port={}
        self.local=[[] for _ in range(16)]
        for b in range(16):
            for p in range(width*16):
                delta=(b-p//width+8)%16-8
                if abs(delta)<=radius:self.local[b].append((abs(delta),p))

    def learn(self,a,g,events):
        (d,b),(end,y)=events
        if g not in ('0','1') or end-d!=9 or not 1<=d<=26 or str(int(b))!=b or not 0<=int(b)<16:
            raise ValueError('invalid timing, context or port')
        other=self.edges.get((0,str(1-int(g)),1),())
        best=-1
        candidates=[]
        for dist,p in self.local[int(b)]:
            if p not in self.port:
                rank=self.radius-dist
            elif (self.reuse and self.port[p]==b
                  and (9,(2,y,0)) in self.edges[(1,str(p),0)]
                  and (d,(1,str(p),0)) not in other):
                rank=self.radius+1
            else:continue
            if rank>best:best,candidates=rank,[p]
            elif rank==best:candidates.append(p)
        if not candidates:return False
        p=self.rng.choice(candidates)
        super().learn(a,g,[(d,str(p)),(end,y)])
        self.port[p]=b
        return True

    def recall(self,*args,**kw):
        return [(t,l,self.port[int(x)] if l==1 else x)
                for t,l,x in super().recall(*args,**kw)]

    def save(self,path):
        # Encode the port in the serialized pair label, once logically per pair.
        m=Memory()
        def enc(v):
            l,x,k=v
            return (l,x+','+self.port[int(x)],k) if l==1 else v
        for u,edges in self.edges.items():
            for d,v in edges:m.edges[enc(u)].add((d,enc(v)))
        m.save(path)

    @classmethod
    def load(cls,path,width=8,radius=1,reuse=True,seed=0):
        m=cls(width,radius,reuse,seed)
        def dec(v):
            l,x,k=v
            if l!=1:return v
            p,b=x.split(',')
            if (not 0<=int(b)<16 or not any(i==int(p) for _,i in m.local[int(b)])
                or m.port.setdefault(int(p),b)!=b):raise ValueError('bad port')
            return l,p,k
        for u,edges in Memory.load(path).edges.items():
            for d,v in edges:m.edges[dec(u)].add((d,dec(v)))
        return m
