import numpy as np,csv
from pathlib import Path
x={}
for s in range(103000,103064):
    for r in csv.reader(open(f'raw/{s}.csv')):
        a,e,l,w,o,g=r[1:7]
        k=s,a,int(e),int(l),w,o,g
        assert k not in x
        x[k]=r[7:]
for (s,a,e,l,w,o,g),row in x.items():
    base=x[s,a,e,l,'base','none','none']
    if g=='SIF' and o=='swap':assert row[2:]==base[4:]+base[2:4]
    if g=='SIF' and o=='zero':assert row[2:4]==row[4:]
    if w=='late' and o=='swap' and g=='S':assert row==base
    if w=='base' and a in ['W','C','CR']:assert row[:2]==x[s,'W',0,l,w,o,g][:2]
def vec(l,e=512,g='none',k='both'):
    out=[]
    for s in range(103000,103064):
        a=x[s,'W',e,l,'base' if g=='none' else 'late','none' if g=='none' else 'swap',g]
        ans=[int(a[i]) for i in (2,4)]
        out.append(dict(both=ans==[2,5],live=int(a[0])>0,corr=(int(ans[0]==2)+int(ans[1]==5))*.5,opp=(int(ans[0]==5)+int(ans[1]==2))*.5)[k])
    return np.array(out)*100.
diff=[vec(6)-vec(6,0),vec(3)-vec(12)]+[vec(3,k='corr')-vec(3,g=g,k='corr') for g in 'IF']+[vec(3,g='I',k='opp')-vec(3,g='F',k='opp'),vec(12,k='live')-vec(12)]
rows=[r.split() for r in Path('summary.txt').read_text().splitlines() if r.startswith('test ')]
assert len(rows)==len(diff)==6
for r,v in zip(rows,diff):
    m=v.mean();h=v.std(ddof=1)*3.5/8
    assert int(r[2])==np.count_nonzero(v)
    np.testing.assert_allclose([m,m-h,m+h],list(map(float,r[3:6])),atol=.00000051,rtol=0)
print('상태 대조, 여섯 구간 검산 완료')
