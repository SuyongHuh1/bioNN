import csv,statistics as st,math,collections
rows=list(csv.DictReader(open('cases.csv')))
seeds=list(range(383000,383016))
data=collections.defaultdict(dict)
for r in rows:
    a=r['answers'];i=int(r['seed']);k=r['arm']
    assert i in seeds and k not in data[i] and float(r['err'])<=1e-5
    if a=='burst':
        print('burst',i,k)
        data[i][k]=None
        continue
    assert len(a)==80 and set(a)<=set('10st')
    data[i][k]=[a.count(x)*1.25 for x in '10st']
    data[i][k].append(data[i][k][0]-data[i][k][1])
assert len(rows)==240 and all(data[i].keys()==data[seeds[0]].keys() for i in seeds)
print('max row error',max(float(r['err']) for r in rows))
print('arm hit wrong silent tie S')
for k in data[seeds[0]]:
    z=[d[k] for d in data.values() if d[k]!=None]
    if len(z)==16:print(k,*('%.3f'%st.mean(v) for v in zip(*z)))
def check(label,pos,neg):
    if any(d[k]==None for d in data.values() for k in pos+neg):
        print(label,'보류');return
    z=[sum(d[k][-1] for k in pos)-sum(d[k][-1] for k in neg) for d in data.values()]
    m=st.mean(z);e=4.5*st.stdev(z)/math.sqrt(len(z))
    print(label,'%.3f [%.3f,%.3f]'%(m,m-e,m+e),'지지' if m-e>5 else '기각' if m+e<=5 else '미결')
check('S11',['F11'],[])
for p in 'FP':
    for k in ['01','10']:check('11-'+p+k,['F11'],[p+k])
    check('I'+p,['F11',p+'00'],[p+'01',p+'10'])
for k in ('R10','M10','S10','R01','M01','S01','R11','M11'):
    check('11-'+k,['F11'],[k])
