"""Q3-Core v1. Python 3.10+, no repository or package dependencies."""
import argparse
import json
import os
import random
import sys
import tempfile
from collections import Counter, defaultdict
from heapq import heappop, heappush
from pathlib import Path


def symbols(values):
    if isinstance(values, (str, int)):
        values = [values]
    if not all(type(x) in (int, str) and str(x) for x in values):
        raise ValueError("expected nonempty symbols")
    return sorted(set(map(str, values)))


def frame(a=(), g=(), b=(), y=()):
    """Encoder boundary: sets of simultaneous spikes, one frame per tick."""
    a, g, b, y = map(symbols, (a, g, b, y))
    if bool(a) != bool(g):
        raise ValueError("cue and context must arrive together")
    if any(x not in B_CODES for x in b):
        raise ValueError("B must be in 0..15")
    return a, g, b, y


B_CODES = tuple(map(str, range(16)))


class Calibration:
    """Per-B delay counters. No episode boundaries or labelled lags."""
    def __init__(self):
        self.counts = [[0]*27 for _ in B_CODES]
        self.history = 0

    def step(self, onset=False, b=()):
        for x in symbols(b):
            if x not in B_CODES:
                raise ValueError("B must be in 0..15")
            for d in range(1, 27):
                self.counts[int(x)][d] += (self.history >> (d-1)) & 1
        self.history = ((self.history << 1) | int(bool(onset))) & ((1 << 26)-1)

    def finish(self, seed=0):
        rng = random.Random(seed)
        result = []
        for counts in self.counts:
            order = sorted(range(1, 27), key=lambda d: (-counts[d], rng.random()))
            if not counts[order[1]]:
                raise ValueError("need two observed delays at every B")
            result.append(sorted(order[:2]))
        return result


class Core:
    """Two-rail cells represented by their common contact sets."""
    def __init__(self, delays, mode='raw', seed=0, width=8):
        if mode not in ('raw','controlled') or type(width) is not int or width < 1:
            raise ValueError("invalid mode or width")
        if len(delays) == 2 and all(type(x) is int for x in delays):
            delays = [delays]*16
        if len(delays) != 16 or any(len(x)!=2 or any(type(v) is not int for v in x)
                                   or not 1<=x[0]<x[1]<=26 for x in delays):
            raise ValueError("need a sorted delay pair per B, range 1..26")
        self.delays = [list(x) for x in delays]
        self.delta = delays[0][1]-delays[0][0]
        if mode=='controlled' and (self.delta<2 or len(set(map(tuple, delays)))!=1):
            raise ValueError("controlled mode requires a common pair separated by >=2 ticks")
        self.mode, self.width = mode, width
        self.write_rng = random.Random(seed+100000)
        self.split_rng = random.Random(seed+1)
        self.rank = [{x:self.split_rng.random() for x in B_CODES} for _ in range(2)]
        self.neighbors = []
        for b in range(16):
            self.neighbors.append([(abs((b-p//width+8)%16-8),p) for p in range(width*16)
                                   if (b-p//width)%16 in (0,1,15)])
        self.t = 0
        self.releases = 0
        self.pending = None
        self.cooldown = 0
        self.past = {}
        self.traces = {}
        self.heap = []
        self.seq = 0
        self.cells = {}
        self.last = [-1]*(16*width)
        self.stats = Counter()

    def _split(self, active, layer):
        if len(active)<2:
            return {x:(0,1) for x in active}
        order = sorted(active, key=lambda x: self.rank[layer].get(x, 1.0))
        offset = self.split_rng.randrange(2)
        return {x:((j+offset)%2,) for j,x in enumerate(order)}

    def _race(self, a, g, d, b, y):
        # Constant charging to threshold 32, then one tick of inhibition.
        times = defaultdict(list)
        for dist,p in self.neighbors[int(b)]:
            v = self.write_rng.randrange(16)-16*dist
            c = self.cells.get(p)
            if c:
                v += 16*((3+dist)*(c['b']==b)+3*(c['y']==y)-5
                         -5*(d in c['g'] and c['g'][d]!=g))
            if 32-v<=48:
                times[32-v].append(p)
        if not times:
            return 48, []
        elapsed = min(times)
        winners = times[elapsed]
        for _ in range(2):
            if len(winners)==1:
                break
            bins = defaultdict(list)
            for p in winners:
                bins[self.write_rng.randrange(1,17)].append(p)
            tick = min(bins)
            winners = bins[tick]
            elapsed += 1+tick
        return elapsed, winners

    def _launch(self, t, job, left):
        elapsed, winners = self._race(*job)
        self.seq += 1
        self.stats['refused'] += int(not winners)
        self.stats['multi'] += int(len(winners)>1)
        heappush(self.heap, (t+elapsed+1,self.seq,t,winners,job,left))

    def _commit(self):
        group = []
        while self.heap and self.heap[0][0]==self.t:
            group.append(heappop(self.heap))
        hits = Counter(p for item in group for p in item[3])
        retry = []
        for _,_,start,winners,job,left in group:
            a,g,d,b,y = job
            written = False
            for p in winners:
                if self.last[p]>start or hits[p]>1:
                    self.stats['cancel'] += 1
                    continue
                c = self.cells.setdefault(p,dict(b=b,y=y,a=set(),g={}))
                assert (c['b'],c['y'],c['g'].get(d,g))==(b,y,g)
                c['a'].add((d,a))
                c['g'][d] = g
                self.last[p] = self.t
                written = True
            if written:
                self.stats['writes'] += 1
            elif winners and left:
                retry.append(job)
        for job in retry:
            self.stats['retries'] += 1
            self._launch(self.t,job,0)

    def step(self, a=(), g=(), b=(), y=()):
        """Advance one tick. Return released cue or None. B/Y are observed now."""
        aa,gg,bb,yy = frame(a,g,b,y)
        if self.mode=='controlled':
            if aa and (self.cooldown or len(aa)!=1 or len(gg)!=1):
                raise ValueError("request one cue pair, minimum interval 4")
            self.cooldown = 3 if aa else max(0,self.cooldown-1)
            if self.pending:
                aa,gg = self.pending
                self.pending = None
            elif aa and self.releases & (1 << (self.delta-1)):
                self.pending = (aa,gg)
                aa,gg = [],[]
                self.stats['wait'] += 1
            self.releases = ((self.releases << 1)|int(bool(aa))) & ((1<<self.delta)-1)
        self._commit()
        t = self.t
        if aa:
            self.past[t] = (aa,gg,(t%4)//2)
        if bb:
            port = self._split(bb,0)
            self.traces[t] = [(x,z,d,u,p) for d in range(1,27) if t-d in self.past
                              for xs,zs,p in [self.past[t-d]] for x in xs for z in zs
                              for u in bb if d in self.delays[int(u)] and p in port[u]]
        dest = self._split(yy,1)
        for x,z,d,u,p in self.traces.pop(t-9,()):
            for v in yy:
                if p in dest[v]:
                    self.stats['requests'] += 1
                    self._launch(t,(x,z,d,u,v),1)
        self.past.pop(t-26,None)
        self.t += 1
        return (aa,gg) if aa else None

    def flush(self):
        """After the source has finished, drain transient traces and writes."""
        if self.pending:
            raise ValueError("the source must receive its pending grant first")
        while self.heap or self.past or self.traces or self.releases or self.cooldown:
            self.step()

    def spikes(self,a,g):
        """Read a committed snapshot without advancing or modifying learning."""
        aa,gg = set(symbols(a)),set(symbols(g))
        out = []
        for p,c in self.cells.items():
            for d,ctx in c['g'].items():
                if ctx in gg and any((d,x) in c['a'] for x in aa):
                    out.append((d,str(p),c['b'],c['y']))
        return sorted(out)

    def recall(self,a,g):
        """Decode B ports and threshold two identical incoming rails at Y."""
        hits = self.spikes(a,g)
        events = [(d,1,p,b) for d,p,b,_ in hits]
        events.extend((t,2,y,y) for t,y in {(d+9,y) for d,_,_,y in hits})
        return [(t,l,x) for t,l,_,x in sorted(events)]

    def summary(self):
        edges = sum(2*len(c['a'])+2*len(c['g'])+4 for c in self.cells.values())
        return dict(tick=self.t,pairs=len(self.cells),edges=edges,
                    in_flight=len(self.heap),**self.stats)

    def save(self,path):
        data = dict(version=1,delays=self.delays,mode=self.mode,width=self.width,
                    rng=[r.getstate() for r in (self.write_rng,self.split_rng)])
        for k in ('rank','t','releases','pending','cooldown','past','traces',
                  'heap','seq','last','stats'):
            data[k]=getattr(self,k)
        data['cells']={p:{**c,'a':sorted(c['a'])} for p,c in self.cells.items()}
        with tempfile.NamedTemporaryFile('w',dir=Path(path).parent,delete=False) as f:
            json.dump(data,f,separators=(',',':'))
        os.replace(f.name,path)

    @classmethod
    def load(cls,path):
        data=json.loads(Path(path).read_text())
        if data['version']!=1:
            raise ValueError("unknown checkpoint version")
        m=cls(data['delays'],data['mode'],width=data['width'])
        for k in ('rank','t','releases','pending','cooldown','heap','seq','last'):
            setattr(m,k,data[k])
        for k in ('past','traces','cells'):
            setattr(m,k,{int(p):v for p,v in data[k].items()})
        m.heap=[tuple(x) for x in m.heap]
        for c in m.cells.values():
            c['a']=set(map(tuple,c['a']))
            c['g']={int(d):v for d,v in c['g'].items()}
        m.stats=Counter(data['stats'])
        for r,state in zip((m.write_rng,m.split_rng),data['rng']):
            r.setstate((state[0],tuple(state[1]),state[2]))
        return m


def main():
    parser=argparse.ArgumentParser(description='One JSON command per line. Save writes the checkpoint.')
    parser.add_argument('checkpoint')
    parser.add_argument('--mode',choices=('raw','controlled'),default='raw')
    parser.add_argument('--seed',type=int,default=0)
    parser.add_argument('--delays',type=int,nargs=2)
    parser.add_argument('--calibration',help='JSON lines with onset and b, one per tick')
    args=parser.parse_args()
    if Path(args.checkpoint).exists():
        if args.delays or args.calibration:
            parser.error('use a new checkpoint for calibration')
        net=Core.load(args.checkpoint)
    else:
        if bool(args.delays)==bool(args.calibration):
            parser.error('choose --calibration or --delays for a new circuit')
        delays=args.delays
        if args.calibration:
            cal=Calibration()
            with open(args.calibration) as f:
                for line in f:
                    cal.step(**json.loads(line))
            delays=cal.finish(args.seed)
        net=Core(delays,args.mode,args.seed)
    for line in sys.stdin:
        cmd=json.loads(line)
        op=cmd.pop('op','tick')
        if op=='tick':
            result={'tick':net.t,'grant':net.step(**cmd)}
        elif op=='read':
            result=net.recall(**cmd)
        elif op=='flush':
            net.flush()
            result=net.summary()
        elif op=='save':
            net.save(args.checkpoint)
            result=net.summary()
        elif op=='stats':
            result=net.summary()
        else:
            raise ValueError('unknown operation')
        print(json.dumps(result,ensure_ascii=False),flush=True)


if __name__=='__main__':
    main()
