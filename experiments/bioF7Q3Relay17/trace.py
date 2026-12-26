"""Explicit tick-driven writing. Binary potential delay contacts, one active trial at a time."""
from relay import Relay,json

class Trace(Relay):
    def start(self,a,g):
        if g not in ('0','1'):raise ValueError('binary g')
        self.live=self.cue(a,g)
        self.t=0
        self.trace=None

    def step(self,b=None,y=None):
        self.t+=1
        if b is not None:
            if self.trace is not None or self.t>26:raise ValueError('invalid B')
            # Pending contacts from the two input spikes at the current delay.
            # Only B's local population is eligible for the next nine ticks.
            self.trace=(self.t,b,self.live)
        if self.trace is None:return False
        d,b,pre=self.trace
        if self.t-d<9:return False
        self.trace=None
        self.live=None
        if y is None:return False
        post={(2,y,k) for k in range(2)}
        pool=[json.dumps([b,k]) for k in range(self.width)]
        self.rng.shuffle(pool)
        def score(name):
            out=self.edges.get((1,name,0),())
            if not out:return 1
            aligned=any((9,v) in out for v in post)
            if self.rule!='blind' and not aligned:return 0
            # Local g inputs with a set weight on this particular delay.
            used={(0,g,1) for g in ('0','1')
                  if (d,(1,name,0)) in self.edges.get((0,g,1),())}
            if self.rule!='no_guard' and used-pre:return 0
            return 2
        rank,winner=max(((score(x),x) for x in pool),key=lambda z:z[0])
        if not rank:return False
        for k in range(2):
            u=(1,winner,k)
            for s in pre:self.edges[s].add((d,u))
            for v in post:self.edges[u].add((9,v))
        return True

    def learn(self,a,g,events):
        (d,b),(end,y)=events
        if not 1<=d<=26 or end!=d+9:raise ValueError('invalid timing')
        self.start(a,g)
        for tick in range(1,end):
            self.step(b=b if tick==d else None)
        return self.step(y=y)
