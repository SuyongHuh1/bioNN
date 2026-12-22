import csv
from pathlib import Path
from statistics import mean,stdev
from collections import Counter
seeds=range(103000,103064)
arms=['W','C','CR','H']
levels=[3,6,12,24,48]
assert Path('ref.csv').read_bytes()==Path('actual.csv').read_bytes()
ref={}
for r in csv.reader(open('ref.csv')):
    ref[int(r[0]),r[1],int(r[3])]=int(r[7])
assert len(ref)==768
data={}
for s in seeds:
    with open(f'raw/{s}.csv') as f:
        for seed,a,e,l,w,o,g,h,d,x,u,y,v in csv.reader(f):
            e,l=int(e),int(l)
            key=(s,a,e,l,w,o,g)
            assert int(seed)==s and key not in data and len(u)==len(v)==96
            x,y=int(x),int(y)
            n=int(x==2)+int(y==5)
            rob=int(x==5)+int(y==2)
            if w=='base' and l==3:assert n==ref[s,a,e]
            if g=='SIF' and o=='zero':assert u==v
            if g=='SIF' and o=='swap':assert data[s,a,e,l,'base','none','none']['corr']==rob*50
            data[key]=dict(both=100*(n==2),corr=50*n,opp=50*rob,same=100*(u==v),hd=int(h),fd=float(d),live=100*(int(h)>0))
assert len(data)==28160
def get(a,l,k,w='base',o='none',g='none',e=512):
    return [data[s,a,e,l,w,o,g][k] for s in seeds]
def pairs(v):return sum(v)//100
def avg(v):return round(mean(v),5)
with open('bycondition.csv','w') as f:
    c=csv.writer(f);c.writerow(['arm','epoch','length','when','op','group','both_n','correct_pct','opposite_pct','equal_n','different_history_n','mean_bits','mean_abs_fatigue'])
    for a,e,l,w,o,g in sorted(set(key[1:] for key in data)):
        v=[get(a,l,k,w,o,g,e) for k in ('both','corr','opp','same','live','hd','fd')]
        c.writerow([a,e,l,w,o,g,pairs(v[0]),avg(v[1]),avg(v[2]),pairs(v[3]),pairs(v[4]),avg(v[5]),mean(v[6])])
for a in arms:
    for l in levels:
        print(a,l,'init',pairs(get(a,l,'both',e=0)),'both',pairs(get(a,l,'both')),'corr',avg(get(a,l,'corr')),'same',pairs(get(a,l,'same')),'live',pairs(get(a,l,'live')),'bits',avg(get(a,l,'hd')),'fatigue',avg(get(a,l,'fd')))
    for w in ['early','late']:
        for o in ['zero','swap']:
            print(a,w,o,'S/I/F/SI/SIF',[(pairs(get(a,3,'both',w,o,g)),avg(get(a,3,'corr',w,o,g)),avg(get(a,3,'opp',w,o,g))) for g in ['S','I','F','SI','SIF']])
def test(tag,x,y):
    d=[i-j for i,j in zip(x,y)]
    m=mean(d);h=3.5*stdev(d)/8
    nz=sum(i!=0 for i in d)
    print('test',tag,nz,*[round(v,6) for v in (m,m-h,m+h)],0 if nz<8 else int(m>h)-int(m< -h))
test('six',get('W',6,'both'),get('W',6,'both',e=0))
test('decay',get('W',3,'both'),get('W',12,'both'))
for g in 'IF':test(g,get('W',3,'corr'),get('W',3,'corr','late','swap',g))
test('redirect',*[get('W',3,'opp','late','swap',g) for g in 'IF'])
test('residual',get('W',12,'live'),get('W',12,'both'))
print('W trajectories',Counter(tuple(int(data[s,'W',512,l,'base','none','none']['both']>0) for l in levels) for s in seeds))
