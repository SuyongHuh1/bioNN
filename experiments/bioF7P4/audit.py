import csv,glob
from pathlib import Path
from collections import Counter
import numpy as np
assert Path('ref.csv').read_bytes()==Path('actual.csv').read_bytes()
values={}
for path in sorted(glob.glob('raw/*.csv')):
    for row in csv.reader(open(path)):
        s,l,d,e,w,i,j=map(int,row[:7])
        values[s,l,d,e]=(i,j,row[7]==row[8])
assert len(values)==3200
def group(l,d,e=512):
    return [values[s,l,d,e] for s in range(103000,103064)]
for r in csv.DictReader(open('matrix.csv')):
    g=group(*map(int,[r['train'],r['test'],r['epochs']]))
    assert sum((i,j)==(2,5) for i,j,_ in g)==int(r['both_n'])
    assert sum(int(i==2)+int(j==5) for i,j,_ in g)*100/128==float(r['correct_pct'])
    assert sum(v for i,j,v in g)==int(r['equal_n'])
for row in Path('summary.txt').read_text().splitlines():
    if not row.startswith('test '):continue
    d=int(row.split()[1])
    v=np.array([int(a[:2]==(2,5))-int(b[:2]==(2,5)) for a,b in zip(group(d,d),group(3,d))])*100
    m=v.mean();h=3.5*v.std(ddof=1)/8
    np.testing.assert_allclose([m,m-h,m+h],list(map(float,row.split()[2:5])),atol=.000006,rtol=0)
print('점검 완료. 사후 관찰로 동일 길이 검사에서 자극 1을 두 문맥에 모두 출력한 시드 수와 개별 출력 빈도를 집계한다.')
for l in [3,6,12,24,48]:
    g=group(l,l)
    print(l,sum(i==j==1 for i,j,_ in g),Counter(y for i,j,_ in g for y in [i,j]))
