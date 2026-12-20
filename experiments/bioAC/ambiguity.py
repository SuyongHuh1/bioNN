"""Two possible target circuits. Only the first output pair is symmetric."""
from itertools import combinations
import csv
def forward(x,cut):
 bits=[(x>>i)&1 for i in range(8)]
 groups=[(0,1,2),(0,1,2),(2,4,5),(5,6,7)]
 return tuple(int(sum(bits[j] for h,j in enumerate(ids) if (i,h) not in cut)>=2) for i,ids in enumerate(groups))
a={(0,0),(0,1)}
b={(1,0),(1,1)}
rows=[]
for x in range(256):
 y=forward(x,set())
 t=forward(x,a)
 u=forward(x,b)
 assert (t==y)==(u==y)
 rows.append([x,*(''.join(map(str,v)) for v in [y,t,u]),int(y==t),int(y==u),int(t!=u)])
with open('ambiguity.csv','w') as f:
 w=csv.writer(f);w.writerow(['x','base','goalA','goalB','rewardA','rewardB','ambiguous']);w.writerows(rows)
assert sum(r[-1] for r in rows)==128
print('Same rewards 256/256, different correct answers 128/256')
