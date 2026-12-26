"""Small feed-forward, event-driven memory. Python 3.10+, standard library."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import os
import tempfile

class Memory:
    def __init__(self, max_delay=26):
        if type(max_delay) is not int or max_delay < 1:
            raise ValueError("max_delay must be a positive integer")
        self.max_delay = max_delay
        # A sparse representation of binary synapses. No episode list.
        self.edges = defaultdict(set)

    @staticmethod
    def node(layer, symbol, rail):
        if not isinstance(symbol,str) or not symbol:
            raise ValueError("nonempty string symbol required")
        return (layer,symbol,rail)

    def cue(self,a,g):
        return {self.node(0,x,k) for k,x in enumerate((a,g)) if x is not None}

    def learn(self,a,g,events):
        """Teacher-clamped write. Events are (absolute tick, stimulus name)."""
        pre=self.cue(a,g)
        if len(pre)!=2 or not events:
            raise ValueError("two cues and at least one event required")
        pending=[]
        last=0
        for layer,(t,symbol) in enumerate(events,1):
            if type(t) is not int or not 1<=t-last<=self.max_delay:
                raise ValueError("successive spikes must be 1..max_delay ticks apart")
            post={self.node(layer,symbol,k) for k in (0,1)}
            # Emulate parallel fixed-delay contacts. Only pre arrivals coinciding
            # with a clamped postsynaptic spike set a bit. Other weights persist.
            for src in pre:
                for dst in post:
                    pending.append((src,(t-last,dst)))
            pre,last=post,t
        for src,edge in pending:self.edges[src].add(edge)

    def recall(self,a=None,g=None,*,offset=0,hold=0,horizon=None,blocked=()):
        """No supplied target, latency, or step count. All ties remain visible."""
        if type(offset) is not int or offset<0:raise ValueError("negative cue offset")
        if hold not in (0,1):raise ValueError("hold must be zero or one tick")
        previous={}
        queue=defaultdict(lambda:defaultdict(set))
        def fire(src,t):
            for d,dst in self.edges.get(src,()):
                if horizon is None or t+d<=horizon:
                    queue[t+d][dst].add(src)
        for cell in self.cue(a,g):fire(cell,offset if cell[2] else 0)
        result=[]
        while queue:
            t=min(queue)
            arrivals=queue.pop(t)
            fired=set()
            for u,v in arrivals.items():
                last,active=previous.pop(u,(-2,set()))
                if hold and t==last+1:
                    v=v|active
                if len(v)>=2:
                    if u[0] not in blocked:fired.add(u)
                elif hold:
                    previous[u]=(t,v)
            for u in fired:fire(u,t)
            result.extend((t,layer,x) for layer,x,k in sorted(fired) if k==0)
        return result

    def save(self,path):
        dest=Path(path)
        blob={'version':1,'max_delay':self.max_delay,
              'edges':[[src,d,dst] for src in sorted(self.edges) for d,dst in sorted(self.edges[src])]}
        with tempfile.NamedTemporaryFile('w',dir=dest.parent,delete=False,encoding='utf-8') as f:
            json.dump(blob,f,ensure_ascii=False)
        os.replace(f.name,dest)

    @classmethod
    def load(cls,path):
        blob=json.loads(Path(path).read_text(encoding='utf-8'))
        if blob['version']!=1:raise ValueError("unsupported memory")
        m=cls(blob['max_delay'])
        for a,d,b in blob['edges']:
            src,dst=m.node(*a),m.node(*b)
            if (type(d) is not int or not 1<=d<=m.max_delay or
                type(src[0]) is not int or src[0]<0 or dst[0]!=src[0]+1 or
                src[2] not in (0,1) or dst[2] not in (0,1)):
                raise ValueError("invalid synapse")
            m.edges[src].add((d,dst))
        return m

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['write','read'])
    p.add_argument('file',type=Path)
    p.add_argument('cue')
    p.add_argument('context')
    p.add_argument('events',nargs='*',help='e.g. 7:B 16:Y')
    p.add_argument('--offset',type=int,default=0,help='delay the context cue by this many ticks')
    p.add_argument('--hold',action='store_true',help='retain an unmatched arrival for one tick')
    args=p.parse_args()
    if args.action=='read' or args.file.exists():m=Memory.load(args.file)
    else:m=Memory()
    if args.action=='write':
        events=[v.split(':',1) for v in args.events]
        m.learn(args.cue,args.context,[(int(t),s) for t,s in events])
        m.save(args.file)
    elif args.events:p.error("read takes only the two cues")
    print(json.dumps(m.recall(args.cue,args.context,offset=args.offset,hold=args.hold),ensure_ascii=False))
