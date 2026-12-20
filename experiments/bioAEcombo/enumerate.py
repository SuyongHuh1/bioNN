from itertools import combinations
from collections import Counter
def layer(a,x):
 return {sum((int((i^v).bit_count()>=2)<<j) for j,v in enumerate(a)) for i in x}
c=Counter(len(layer(a,range(16))) for a in combinations(range(16),4))
print('distinct polarity sets', c)
assert max(c)==12
x=set(range(16))
for _ in range(32):
 x=layer([15,14,13,11],x)
 assert len(x)==12
