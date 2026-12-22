import csv,numpy as np
from pathlib import Path
assert Path('actual.csv').read_bytes()==Path('ref.csv').read_bytes()
rows=list(csv.DictReader(open('cases.csv')))
assert len(rows)==512
for r in rows:
    s,a=r['seed'],r['arm']
    v=np.loadtxt(f'raw/{s}_{a}.csv',dtype=int,delimiter=',')
    k=3 if r['score']=='strict' else 5
    x,y=v[:,k:k+2].T==4
    joint=x&y
    edge=np.diff(np.r_[0,joint,0])
    runs=np.where(edge==-1)[0]-np.where(edge==1)[0]
    def first(mask):return str(mask.argmax()) if mask.any() else ''
    assert r['loss']==(first(~x) if x[0] else '')
    assert r['gain']==first(y) and r['first']==first(joint)
    assert int(r['longest'])==max(runs,default=0) and int(r['duration'])==joint.sum()
    assert int(r['end'])==joint[-1]
print('두 판독법 512행 검산 완료')
