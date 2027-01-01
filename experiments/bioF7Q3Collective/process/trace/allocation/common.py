import csv,statistics as st,math,collections
def read(name,count=3500):
    d=collections.defaultdict(list)
    for row in csv.DictReader(open(name+'.csv')):
        m=row.pop('mode');i=int(row.pop('seed'))
        d[m,i].append({k:int(v) for k,v in row.items()})
    assert len(d)==count
    return d
def table(name,data,modes='OKASTXF',compare=None):
    with open(name+'.txt','w') as f,open(name+'Diff.txt','w') as g:
        print('mode',*next(iter(data.values())),file=f)
        print('mode ref metric diff low high',file=g)
        for m in modes:
            a={i:r for (t,i),r in data.items() if t==m}
            assert len(a)==500
            print(m,*(round(st.mean(v[k] for v in a.values()),4) for k in next(iter(a.values()))),file=f)
            for ref in (compare or {'T':['K','X','A','S']}).get(m,['K']):
                for k in next(iter(a.values())):
                    x=[r[k]-data[ref,i][k] for i,r in a.items()]
                    v=st.mean(x);w=1.96*st.stdev(x)/math.sqrt(len(x))
                    print(m,ref,k,*(round(b,4) for b in [v,v-w,v+w]),file=g)
def n(x):return x.bit_count()
def metrics(r):
    v=r['final']
    return dict(total=n(v),early=n(v&127)*100/7,first=100*(v&1),middle=n((v>>7)&127)*100/7,recent=n(v>>14)*100/7,new=n(r['first'])*100/21,lastHit=n(r['last'])*100/21,pairs=r['pairs'],activeR=r['activeR'],tagged=r['stable'],reuse=r['reused'],updates=r['writes']+r['deleted'])
