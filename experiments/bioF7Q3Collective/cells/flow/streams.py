"""Active shared coordinate, unique addresses, unit mismatch charges."""
from itertools import permutations
from math import exp
from collections import defaultdict
def run(seq,rule,dt=1):
    h=defaultdict(float); last={}; spent=set(); fired=[]
    for j,e in enumerate(seq):
        for k in h:h[k]*=exp(-dt/40)
        a,b={'X':'AB','Y':'AC','Z':'DB','W':'DC'}[e]
        if rule=='pair':keys=[a+b]
        elif rule=='src':
            if last.get(a)!=b:h[a]=0
            last[a]=b;keys=[a]
        elif rule=='dst':
            if last.get(b)!=a:h[b]=0
            last[b]=a;keys=[b]
        else:
            keys=[a,b]
            if rule=='reset':
                for k in h:
                    if k not in keys:h[k]=0
        for k in keys:h[k]+=1
        tag=a+b if rule=='pair' else b
        if min(h[k] for k in keys)>=2.6 and tag not in spent:
            fired.append((e,j+1));spent.add(tag)
            for k in keys:h[k]=0
    return fired
print('letters orders rule Xhit anyFalse exact firstX_mean')
for letters in ['XXXZZ','XXXYY','XXXWW','XXXYYZZ','XYYZZ','XXYYZZ','XXXZZZ']:
    seqs=sorted(set(permutations(letters)))
    truth={k for k in letters if letters.count(k)>=3}
    for rule in ['pair','split','reset','src','dst']:
        hits=[];false=exact=0
        for seq in seqs:
            f=run(seq,rule)
            out={k for k,j in f}
            if 'X' in out:hits.append(next(j for k,j in f if k=='X'))
            false+=bool(out-truth)
            exact+=out==truth
        print(letters,len(seqs),rule,len(hits),false,exact,round(sum(hits)/len(hits),3) if hits else '-')
