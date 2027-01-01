import csv,statistics as st,math,collections
z=collections.defaultdict(list)
for row in csv.DictReader(open('scores.csv')):
    m=row.pop('method');r={k:int(v) for k,v in row.items()};loss=r.pop('loss')
    assert 0<=r['rareOK']<=r['rareN']<2592 and r['path']<=r['final']
    v={k:100*r[k]/d for k,d in zip('event exc rel order noise route loop final path agree'.split(),[84,8,28,12,12,12,12,2592,2592,2592])}
    v['rare']=100*r['rareOK']/r['rareN']
    v['common']=100*(r['final']-r['rareOK'])/(2592-r['rareN'])
    v['live']=r['live']
    z[m,loss].append(v)
assert len(z)==46 and all(len(a)==500 for a in z.values())
assert all(a['order']==a['loop']==0 for a in z['static',0])
assert all(a['agree']==100 for a in z['full',0])
for k in z:
    if k[1]==0 and k[0] not in ('static','shuffle','naive'):
        for a,b in zip(z[k],z['full',0]):assert a['final']==b['final']
cols=list(v)
fmt=lambda x:round(x,3)
with open('means.csv','w') as s,open('se.csv','w') as t:
    for f in (s,t):print('method,loss',*cols,sep=',',file=f)
    for key,arr in z.items():
        for f,func in [(s,st.mean),(t,lambda x:st.stdev(x)/math.sqrt(len(x)))]:
            print(*key,*[fmt(func([a[k] for a in arr])) for k in cols],sep=',',file=f)
