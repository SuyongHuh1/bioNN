"""Standalone demonstration. The source sees grants. The core sees only spikes."""
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from q3core import Core


def present(net, samples, gaps, jitter=None, echo=False):
    """samples contains (A,g,[(delay,B,Y)...]); known only to the simulated source."""
    schedule = {}
    t = 0
    for sample,gap in zip(samples,gaps,strict=True):
        if t in schedule:
            raise ValueError('simulator accepts one source request per tick')
        schedule[t] = sample
        t += gap
    future = defaultdict(lambda:[[],[]])
    waiting = None
    i = 0
    while schedule or future or waiting:
        a,g = (),()
        if i in schedule:
            a,g,waiting = schedule.pop(i)
        bb,yy = future.pop(i,([],[]))
        grant = net.step(a,g,bb,yy)
        if grant:
            if echo:
                print('grant',net.t-1,grant)
            for d,b,y in waiting:
                shift=0 if jitter is None else jitter()
                if d+shift<=0:
                    raise ValueError('event precedes grant')
                future[i+d+shift][0].append(b)
                future[i+d+9+shift][1].append(y)
            waiting = None
        i += 1
    net.flush()


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'demo.json'
        net=Core([7,21],'controlled',seed=42)
        present(net,[('rain',0,[(7,2,'umbrella'),(21,2,'home')]),
                     ('rain',1,[(7,4,'station')])],[14,14],echo=True)
        net.save(path)
        net=Core.load(path)
        for g in (0,1):
            print('rain',g,net.recall('rain',g))
        print(net.summary())
