from collections import Counter
from itertools import permutations
from math import exp
# Two candidate slots per source. An unseen destination replaces the weakest slot.
def slots(seq):
    bank={};writes=set()
    for e in seq:
        for row in bank.values():
            for v in row:row[v]*=exp(-1/40)
        row=bank.setdefault(e[0],{})
        if e[1] not in row and len(row)==2:del row[min(row,key=row.get)]
        row[e[1]]=row.get(e[1],0)+1
        if row[e[1]]>=2.6:
            writes.add(e);row[e[1]]=0
    return writes
for letters in ['XXXZZ','XXXYY','XXXWW','XXXYYZZ','XYYZZ','XXYYZZ','XXXZZZ','XXXYYVV','XXXYYYVVV']:
    items=sorted(set(permutations(letters)))
    events={'X':'AB','Y':'AC','Z':'DB','W':'DC','V':'AD'}
    truth={events[x] for x,n in Counter(letters).items() if n>=3}
    ys=[slots([events[x] for x in item]) for item in items]
    print(letters,len(items),sum(y==truth for y in ys),sum(bool(y-truth) for y in ys))
