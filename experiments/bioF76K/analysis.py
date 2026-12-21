import csv,gzip,glob,math,itertools,collections,statistics as st
stats=collections.Counter()
groups=collections.defaultdict(list)
outcomes=collections.defaultdict(lambda:[[],[]])
trials=set()
def put(name,x):groups[name].append((seed,x))
def outcome(m):
    p=not(base&15&~m);b=(m>>4).bit_count()>(base>>4).bit_count()
    return (m.bit_count()/8,p,b,p and b)
def avg(rows):return [st.mean(x) for x in zip(*rows)]
def sign(x):return int(x>1e-7)-int(x< -1e-7)
def analyse(lines):
    global seed,base
    while lines:
        tag,*a=lines.popleft()
        assert tag=='B'
        seed,typ,rev,base=map(int,a)
        seen=set()
        for r in range(4):
            trials.add((seed,typ,rev,r))
            rec=lines.popleft();assert rec[:2]==['R',str(r)]
            rows=rec[3];assert rows[:16] not in seen;seen.add(rows[:16])
            e=lines.popleft();assert e[0]=='E'
            t,*ed=map(int,e[1:])
            if not ed:
                assert t==16;stats['empty']+=1;continue
            stats['bundles']+=1;stats['edits']+=len(ed)
            live=set(ed);hist={q:[] for q in ed}
            ret=set();switch=[];early=False;wrong=collections.defaultdict(list)
            for i in range(16):
                entry=lines.popleft();assert entry[0]=='T'
                h,j,f,*moved=map(int,entry[1:])
                assert h==i+1 and j==int(rows[t+h])+4
                label=seed%2^((j>>1)&1)^(j&1)
                if (f>0)!=label:wrong[j].append(i)
                ds={}
                while lines and lines[0][0]=='Q':
                    _,q,A,B,o,x,pf,px,F,X,u=lines.popleft()
                    q,A,B,x,u=map(int,[q,A,B,x,u]);pf,px,F,X=map(float,[pf,px,F,X])
                    assert q in live and q not in ds and A!=B
                    for score,v,y in [(f,pf,F),(x,px,X)]:
                        assert abs((0 if (score>0)==label else -math.expm1(-v/16))-y)<1e-14
                    assert (q in moved)==(u/2**32<F)
                    ret.add(q);ds[q]=F-X;stats['returns']+=1
                    if sign(F-X):
                        stats['pchange']+=1
                        early|=h<=8
                    if (u/2**32<F)!=(u/2**32<X):
                        switch.append((h,q,F,X,u/2**32))
                stats['steps']+=len(live)
                stats['multi_steps']+=sum(bool(sign(d)) for d in ds.values())>=2
                for q in live:hist[q].append(ds.get(q,0))
                live.difference_update(moved)
            end=lines.popleft();assert end[0]=='Y'
            m=int(end[1]);outcomes[seed,typ,rev][int(early)].append(outcome(m))
            for h,q,F,X,u in switch:
                a=lines.popleft();assert a[:3]==['A',str(h),str(q)]
                print('switch',seed,typ,rev,r,h,q,F,X,u,'base full alt',base,m,a[4])
            stats['switches']+=len(switch)
            stats['ret_edges']+=len(ret)
            for q in ret:
                d=hist[q];total=sum(d);mass=sum(map(abs,d))
                put('sum',total);put('mass',mass)
                signs=[sign(x) for x in d if sign(x)]
                if signs:stats['changed_edges']+=1
                if len(signs)>=2:
                    put('ratio',abs(total)/mass)
                    put('all_same',int(len(set(signs))==1))
                    stats['repeated']+=1;stats['consistent']+=len(set(signs))==1
            for q,z in itertools.combinations(ret,2):
                for ix in wrong.values():
                    overlap=[i for i in ix if i<min(len(hist[q]),len(hist[z]))]
                    n=len(overlap)
                    if n<2:continue
                    x={i for i in overlap if sign(hist[q][i])}
                    y={i for i in overlap if sign(hist[z][i])}
                    if 0<len(x)<n and 0<len(y)<n:
                        a=len(x&y);b=len(x)*len(y)/n
                        put('joint',(a-b)/n);put('observed',a/n);put('null',b/n)
                        stats['same_direction']+=sum(hist[q][i]*hist[z][i]>0 for i in x&y)
                        stats['joint_total']+=a
for f in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(f,'rt') as stream:analyse(collections.deque(csv.reader(stream)))
assert len(trials)==3072
for (seed,typ,rev),(u,v) in outcomes.items():
    if u and v:
        for name,a,b in zip(['J','P','B','K'],avg(u),avg(v)):
            put(name,b-a)
print(stats)
print('metric seeds cases mean low high')
for name in ['sum','mass','ratio','all_same','joint','observed','null','J','P','B','K']:
    pool=collections.defaultdict(list)
    for s,x in groups[name]:pool[s].append(x)
    v=[st.mean(a) for a in pool.values()]
    if len(v)<2:print(name,len(v),len(groups[name]));continue
    m=st.mean(v);w=3.2*st.stdev(v)/len(v)**.5
    print(name,len(v),len(groups[name]),m,m-w,m+w)
