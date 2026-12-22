import csv,glob
from pathlib import Path
import numpy as np
J=np.zeros((32,2,5))
count=0
for path in sorted(glob.glob('raw/*.csv')):
    with open(path) as f:
        for line in csv.reader(f):
            s,t,r,a,l,x,y,*cost=map(int,line)
            if l!=4096:continue
            J[s-102000,t//5,a]=sum(((x>>i)&1)+((y>>i)&1) for i in range(4))*12.5
            count+=1
assert count==320
text=Path('summary.txt').read_text().splitlines()
for line in text:
    w=line.split()
    if len(w)!=8 or w[2] not in ('success','J4096'):continue
    i,j=[['W','D','C','DR','CR'].index(k) for k in w[:2]]
    a=(J==100)*100 if w[2]=='success' else J
    d=(a[:,:,i]-a[:,:,j]).mean(1)
    m=d.mean()
    h=d.std(ddof=1)*3.5/np.sqrt(32)
    assert int(w[3])==np.count_nonzero(d)
    np.testing.assert_allclose(list(map(float,w[4:7])),[m,m-h,m+h],atol=.000006)
assert sum(len(l.split())==8 and l.split()[2] in ('J4096','success') for l in text)==6
print('320경로, 6개 사전비교 검산 완료')
