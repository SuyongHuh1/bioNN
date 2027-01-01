import csv,statistics as st,collections,math,sys
prefix=sys.argv[1] if len(sys.argv)>1 else ''
def load(name,n):
    g=collections.defaultdict(list)
    for r in csv.DictReader(open(prefix+name+'.csv')):
        m=r.pop('mode');i=int(r.pop('seed'));g[m,i].append({k:int(v) for k,v in r.items()})
    for (m,i),a in g.items():
        assert [v['step'] for v in a]==list(range(1,n+1))
        assert all(r.get('cue',r.get('g'))==s.get('cue',s.get('g')) for r,s in zip(a,g['O',i]))
    return g
def table(name,d):
    with open(prefix+name+'.txt','w') as f,open(prefix+name+'Diff.txt','w') as g:
        print('mode',*next(iter(d.values())),file=f)
        print('mode vsO diff low high',file=g)
        for m in dict.fromkeys(x for x,i in d):
            rows={i:v for (x,i),v in d.items() if m==x};assert len(rows)==500
            print(m,*(round(st.mean(v[k] for v in rows.values()),4) for k in next(iter(d.values()))),file=f)
            if m=='O':continue
            for k in next(iter(d.values())):
                a=[r[k]-d['O',i][k] for i,r in rows.items()]
                u=st.mean(a);h=1.96*st.stdev(a)/math.sqrt(len(a))
                print(m,k,*(round(y,4) for y in [u,u-h,u+h]),file=g)
p=load('paths',21);out={};events=collections.Counter()
for (m,i),a in p.items():
    f=a[-1];b=f['mask'];early=127
    assert all(r['total']==r['mask'].bit_count() for r in a)
    out[m,i]=dict(final=f['total'],first7=100*(b&early).bit_count()/7,first=100*(b&1),new=100*f['acquired'].bit_count()/21,oldBoth=100*(b&early&f['acquired']).bit_count()/7,mid7=100*((b>>7)&127).bit_count()/7,last7=100*(b>>14).bit_count()/7,pairs=f['pairs'],protected=f['locked'],changes=sum(x['writes']+x['deleted'] for x in a))
    for j in range(1,21):
        c,g=divmod(a[j]['cue'],7)
        for h in range(j):
            if a[j-1]['mask']>>h&1:
                x,y=divmod(a[h]['cue'],7)
                k='context' if x==c else 'symbol' if y==g else 'neither'
                events[m,k,0]+=1;events[m,k,1]+=1-(a[j]['mask']>>h&1)
table('summary',out)
with open(prefix+'overlap.txt','w') as f:
    print('mode shared lost atRisk lossPct',file=f)
    for m,k,l in events:
        if not l:print(m,k,events[m,k,1],events[m,k,0],round(100*events[m,k,1]/events[m,k,0],3),file=f)
with open(prefix+'age.txt','w') as f:
    print('mode position acquiredPct finalPct bothPct firstStillPassPct',file=f)
    for m in dict.fromkeys(x for x,i in p):
        v=[r for (x,i),r in p.items() if x==m]
        for j in range(21):
            print(m,j+1,sum(r[j]['hit'] for r in v)/5,sum(r[-1]['mask']>>j&1 for r in v)/5,sum((r[-1]['mask']>>j&1)*r[j]['hit'] for r in v)/5,sum(r[j]['mask']&1 for r in v)/5,file=f)
if prefix!='f':
    d={}
    for k,r in load('mix',7).items():
        v=r[-1];d[k]=dict(event=100*v['event']/84,relation=100*v['relation']/28,final=100*v['final']/2592,rare=100*v['rhit']/v['rare'])
    table('mixture',d)
