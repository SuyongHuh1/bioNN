import csv,statistics as st,math,collections
def read(name):
    d=collections.defaultdict(list)
    for row in csv.DictReader(open(name+'.csv')):
        m=row.pop('mode');i=int(row.pop('seed'))
        d[m,i].append({k:int(v) for k,v in row.items()})
    assert len(d)==3500
    return d
def table(name,data):
    with open(name+'.txt','w') as f,open(name+'Diff.txt','w') as g:
        print('mode',*next(iter(data.values())),file=f)
        print('mode ref metric diff low high',file=g)
        for m in 'OKASTXF':
            a={i:r for (t,i),r in data.items() if t==m}
            assert len(a)==500
            print(m,*(round(st.mean(v[k] for v in a.values()),4) for k in next(iter(a.values()))),file=f)
            for ref in (['K','X','A','S'] if m=='T' else ['K']):
                for k in next(iter(a.values())):
                    x=[r[k]-data[ref,i][k] for i,r in a.items()]
                    v=st.mean(x);w=1.96*st.stdev(x)/math.sqrt(len(x))
                    print(m,ref,k,*(round(b,4) for b in [v,v-w,v+w]),file=g)
p=read('paths')
single={};cross={};ALL=(1<<21)-1
def n(x):return x.bit_count()
def metrics(r):
    v=r['final']
    return dict(total=n(v),early=n(v&127)*100/7,first=100*(v&1),middle=n((v>>7)&127)*100/7,recent=n(v>>14)*100/7,new=n(r['first'])*100/21,lastHit=n(r['last'])*100/21,pairs=r['pairs'],activeR=r['activeR'],tagged=r['stable'],reuse=r['reused'],updates=r['writes']+r['deleted'])
for key,(a,b,c) in p.items():
    assert [x['arm'] for x in [a,b,c]]==[0,1,2]
    assert a['mid']==b['mid'] and n(a['mid'])==1 and c['mid']==c['freq3']==0
    assert a['freq3']^b['freq3']^a['mid']==ALL and n(a['freq3'])==n(b['freq3'])==10
    assert all(x['freq3']==y['freq3'] for x,y in zip([a,b,c],p['O',key[1]]))
    single[key]=metrics(c)
    ma,mb=metrics(a),metrics(b)
    cross[key]={k:(ma[k]+mb[k])/2 for k in ma}
    def paired(k):
        return ((a[k]&a['freq3'])|(b[k]&b['freq3']),(a[k]&b['freq3'])|(b[k]&a['freq3']))
    high,low=paired('final');h,l=paired('last')
    both=h&l&127;de=n(both)
    cross[key].update(high=n(high)*5,low=n(low)*5,freq=(n(high)-n(low))*5,post3=n(h)*5,post1=n(l)*5,common=de,keep3=n(high&both),keep1=n(low&both))
table('single',single);table('cross',cross)
mix={}
for key,rows in read('mix').items():
    assert len(rows)==7
    r=rows[-1]
    mix[key]=dict(event=100*r['event']/84,relation=100*r['relation']/28,final=100*r['final']/2592,exact=100*r['exact']/2592,rare=100*r['rhit']/r['rare'])
table('mixture',mix)
with open('freq.txt','w') as f:
    print('mode diff3vs1 lo hi earlyBothCount pct3 pct1',file=f)
    for m in 'OKASTXF':
        a=[r for (t,i),r in cross.items() if t==m]
        x=[r['freq'] for r in a];v=st.mean(x);w=1.96*st.stdev(x)/math.sqrt(len(x))
        count=sum(r['common'] for r in a)
        print(m,v,round(v-w,3),round(v+w,3),count,*(round(100*sum(r[k] for r in a)/count,3) for k in ['keep3','keep1']),file=f)
