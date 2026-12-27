import csv,statistics as st
from pathlib import Path
import sys
if len(sys.argv)>1:
    rows=list(csv.reader(open(sys.argv[1])))
    assert [r for r in rows if r[0]=='cross']==list(csv.reader(open('cross.csv')))
    with open('shadow.csv','w') as f:
        csv.writer(f,lineterminator='\n').writerows(r for r in rows if r[0]=='shadow')
lookup={tuple(r[1:5]+r[6:8]):r for r in csv.reader(open('shadow.csv'))}
assert len(lookup)==512
rows=list(csv.DictReader(open('events.csv')))
for r in rows:
    key=tuple(r[k] for k in ('seed','pg','policy','id','d'))
    a,b=[lookup[key+(i,)] for i in '01']
    v=float(b[8])-float(a[8])
    r['J']=v-float(r['Vread']);r['T']=float(r['Vtotal'])-v
    assert abs(r['T']+r['J']-float(r['I']))<1e-12
    if r['W0']=='4' or r['d']=='0':assert abs(r['T'])+abs(r['J'])<1e-12
print('group n I J T')
def report(k,a):
    print(k,len(a),*[round(st.mean(float(r[j]) for r in a),8) for j in ('I','J','T')])
a=[r for r in rows if r['silent']=='1' and r['d']=='256']
report('all',a)
report('trim',[r for r in a if r['q'] not in ('828','3705')])
for seed in sorted(set(r['seed'] for r in a)):report(seed,[r for r in a if r['seed']==seed])
for r in a:report(r['seed']+'_'+r['q'],[r])
