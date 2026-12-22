"""70가지 분할 직접 열거, 초기하분포/수정 사건 검산."""
import csv,itertools,math,sys
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean
from analysis import read,distribution,writes
import numpy as np

for a in range(9):
 for b in range(9):
    hist=Counter(sum(i<a for i in t) for t in itertools.combinations(range(8),b))
    assert np.allclose(distribution(a,b,1),[hist[i]/math.comb(8,b) for i in range(min(a,b)+1)])
# 서로 다른 크기, 한쪽만 있는 층, 같은 선의 재등장이 포함된 작은 수정 묶음
for trials in [[(1,2),(1,7),(4,5),(1,),(2,),(3,),(7,8,9),()],[(1,2),(1,2),(1,2),(1,3),(1,),(2,),(2,),(4,)]]:
 target=Counter(map(len,trials[:4]))
 vals=[]
 for sel in itertools.combinations(range(8),4):
    if Counter(len(trials[i]) for i in sel)!=target:continue
    a,b=set(),set()
    for i,t in enumerate(trials):(a if i in sel else b).update(t)
    vals.append(100*len(a&b)/len(a|b))
 assert math.isclose(mean(vals),writes([trials[:4],trials[4:]])[4])
folder=sys.argv[1]
M={tuple(t[:4]):dict(zip(head[4:],t[4:])) for r in [csv.reader(open(folder+'.metrics.csv'))] for head in [next(r)] for t in r}
parts=list(itertools.combinations(range(8),4))
def union(t):return t[0]|t[1]|t[2]|t[3]
pairs=[(t,tuple(i for i in range(8) if i not in t)) for t in parts]
n=0
for f in sorted(Path(folder).glob('*.trace')):
 for key,F,W in read(f):
    z=M[key];n+=1
    for j in [0,1]:
        rows=[int.from_bytes(F[256*j,h,i],'little') for h in [0,1] for i in range(4)]
        size=int(z['act%du'%j])
        values=[(union([rows[i] for i in t])&union([rows[i] for i in u])).bit_count() for t,u in pairs]
        if size:assert abs(100*sum(values)/(size*70)-float(z['act%dnull'%j]))<1e-9
        counts=defaultdict(Counter);groups=defaultdict(Counter)
        for h,L in enumerate(W):
            for t in L[j*64:j*64+64]:
                groups[len(t)][h]+=1
                for q in t:counts[q][len(t)]+=1
        def all_in(row,h):
            p=1.
            for k,r in row.items():
                g=groups[k];m=g[0]+g[1]
                # 다른 쪽 슬롯을 모두 미등장 위치에서 고르는 경우
                p*=math.comb(m-r,g[1-h])/math.comb(m,g[1-h])
            return p
        if counts:
            v=100*mean(1-all_in(row,0)-all_in(row,1) for row in counts.values())
            assert abs(v-float(z['edit%dnull'%j]))<1e-9
assert n==len(M)
print('audit OK',folder,n)
