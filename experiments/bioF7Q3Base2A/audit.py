import csv, math
from collections import Counter
def read(name):
    with open(name+'.csv') as f:return list(csv.DictReader(f))
scores,cases=read('scores'),read('cases')
assert len(scores)==len(cases)==256
tables=Counter()
for a,b in zip(scores,cases):
    assert all(a[k]==b[k] for k in ['seed','task','arm','cut','count'])
    if a['task']=='F' and a['arm']=='A':tables[a['table']]+=1
    if a['status']!='ok':
        assert float(b['acc'])==0 and b['burst']=='1'
        continue
    f,r=a['fwd'],a['rev']
    if r:
        pairs=Counter(zip(f,r))
        assert pairs['1','1']==float(b['pair'])*.8
        assert float(b['acc'])==(float(b['fwd'])+float(b['rev']))/2
    for char,name in zip('1st0',['acc','silent','tie','wrong']):
        assert math.isclose((f+r).count(char)/len(f+r)*100,float(b[name]),abs_tol=1e-10)
assert len(tables)==8 and set(tables.values())=={2}
print('8표 × 2시드, 128회 학습, 256개 시험 상태 검산 완료')
