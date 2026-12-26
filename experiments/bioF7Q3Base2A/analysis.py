from collect import jobs
import csv,statistics,math
from collections import Counter
rows=list(csv.DictReader(open('scores.csv')))
expected=[(*job,str(k)) for job in jobs for k in range(1 if job[2]=='F' else 3)]
assert [tuple(list(x.values())[:5]) for x in rows]==expected
seeds=list(range(379000,379016))
cases={}
for x in rows:
    f,r=x['fwd'],x['rev']
    seed,t,h,k=int(x['seed']),x['task'],x['arm'],int(x['cut'])
    ok=x['status']=='ok'
    assert x['status'] in ('ok','train','test')
    assert len(f)==80*ok and len(r)==80*ok*(t=='O') and set(f+r)<=set('01st')
    c=Counter(f+r)
    z=1.25/(1+(t=='O'))
    a=dict(acc=z*c['1'],silent=z*c['s'],wrong=z*c['0'],tie=z*c['t'],fwd=1.25*f.count('1'),
        rev=1.25*r.count('1') if t=='O' else None,
        pair=1.25*sum(i==j=='1' for i,j in zip(f,r)) if t=='O' else None,
        count=int(x['count']),mass=float(x['mass']),burst=int(not ok))
    assert sum(a[q] for q in ['acc','silent','wrong','tie'])==100*ok
    if k==2: assert a['count']==cases[seed,t,h,1]['count']
    cases[seed,t,h,k]=a
with open('cases.csv','w') as file:
    w=csv.writer(file)
    w.writerow(['seed','task','arm','cut',*a])
    for key,row in cases.items():w.writerow([*key,*row.values()])
def get(t,h,k=0):return [cases[s,t,h,k] for s in seeds]
def stats(v,lim):
    m=statistics.mean(v)
    e=4.5*statistics.stdev(v)/math.sqrt(len(v))
    result='지지' if m-e>lim else '기각' if m+e<lim else '미결'
    print(f'{m:.3f} [{m-e:.3f}, {m+e:.3f}] > {lim} {result}')
    return result=='지지'
print('task arm cut',*a)
for t in 'FO':
    for h in 'ABCD':
        for k in range(1 if t=='F' else 3):
            v=get(t,h,k)
            print(t,h,k,*['-' if v[0][q] is None else round(statistics.mean(u[q] for u in v),4) for q in a if q!='burst'],sum(u['burst'] for u in v))
for title,weights in [('목표',[-.5,.5,-.5,.5]),('약화 완화',[-.5,-.5,.5,.5]),('상호작용',[1,-1,-1,1])]:
    print(title,end=' ')
    stats([sum(cases[s,'O',h,0]['pair']*w for h,w in zip('ABCD',weights)) for s in seeds],5)
for k in [0,2]:
    print('D',k,'− 1',end=' ')
    stats([a['pair']-b['pair'] for a,b in zip(get('O','D',k),get('O','D',1))],5)
for h in 'BCD':
    passed=not any(u['burst'] for t in 'FO' for k in range(1 if t=='F' else 3) for u in get(t,h,k))
    for t,key,diff,lim in [('F','acc',True,-10),('O','fwd',False,75),('O','rev',False,75),('O','pair',False,50),('O','pair',True,10)]:
        print(h,t,key,'− A' if diff else '',end=' ')
        passed &= stats([x[key]-diff*y[key] for x,y in zip(get(t,h),get(t,'A'))],lim)
    print(h,'후보' if passed else '보류')
