import csv,glob,gzip,collections,statistics as st
events=[]
times=collections.Counter()
trials=set()
def mask(v):
    assert len(v)==8
    return sum(int((x>0)==((seed%2 if j>=4 else rev)^((j>>1)&1)^(j&1)))<<j for j,x in enumerate(v))
def loss(m):return bool(base&15&~m)
def gain(m):return (m>>4).bit_count()>(base>>4).bit_count()
def parse(it):
    global seed,rev,base
    for line in it:
        assert line[0]=='H'
        seed,typ,rev,base=map(int,line[1:])
        seen=set()
        for r in range(4):
            h=next(it)
            assert h[:2]==['R',str(r)] and h[-1] not in seen
            seen.add(h[-1])
            assert all(sorted(h[-1][i:i+4])==list('0123') for i in range(0,16,4))
            p=base
            record={}
            for t in range(16):
                step=next(it)
                assert step[:2]==['T',str(t)]
                m,*ed=map(int,step[2:])
                assert ed==sorted(set(ed)) and (ed or p==m)
                l=loss(m) and 'L' not in record
                g=gain(m) and 'G' not in record
                if l or g:
                    h=next(it)
                    assert h[:3]==['E',str(int(l)),str(int(g))]
                    v=list(map(int,h[3:]))
                    pre,full=v[:8],v[8:]
                    assert mask(pre)==p and mask(full)==m
                    singles=[];minus=[]
                    for q in ed:
                        c=next(it)
                        assert c[:2]==['C',str(q)]
                        z=list(map(int,c[2:]))
                        singles.append(z[:8]);minus.append(mask(z[8:]))
                    one=list(map(mask,singles))
                    if len(ed)==1:assert one==[m] and minus==[p]
                    if len(ed)==2:assert one==minus[::-1]
                    add=[x+sum(y[i]-x for y in singles) for i,x in enumerate(pre)]
                    for name,hit,fn in [('L',l,loss),('G',g,gain)]:
                        if not hit:continue
                        assert not fn(p)
                        solo=sum(map(fn,one))
                        critical=sum(not fn(y) for y in minus)
                        record[name]=[seed,typ,rev,r,name,t+1,base,p,m,len(ed),solo,critical,
                            int(fn(mask(add))),int(full==add),int(l and g),
                            int(any(gain(y) and not loss(y) for y in one)),
                            int(any(gain(y) and not loss(y) for y in minus))]
                p=m
            trials.add((seed,typ,rev,r))
            for name,a in record.items():events.append(a+[int((loss if name=='L' else gain)(p))])
            if len(record)<2:times[next(iter(record),'none')]+=1
            else:
                x,y=record['L'][5],record['G'][5]
                times['same' if x==y else 'Lfirst' if x<y else 'Gfirst']+=1
for f in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(f,'rt') as stream:parse(csv.reader(stream))
assert len(trials)==sum(times.values())==2048
print(times)
with open('events.csv','x') as f:
    w=csv.writer(f)
    w.writerow('seed type rev r event step base before after edits solo critical additive_event additive_scores both safe_solo safe_minus final_event'.split())
    w.writerows(events)
def ci(seq):
    v=list(seq)
    if len(v)<2:return len(v)
    m=st.mean(v);h=3.2*st.stdev(v)/len(v)**.5
    return tuple(round(y,6) for y in [m,m-h,m+h])
def ratios(rows,test):
    a=collections.defaultdict(list)
    for x in rows:a[x[0]].append(int(test(x)))
    return {s:st.mean(v) for s,v in a.items()}
paired={}
for kind in 'LG':
    rows=[x for x in events if x[4]==kind]
    for group,z in [('all',rows),('multi',[x for x in rows if x[9]>=2]),('A3',[x for x in rows if (x[6]&15).bit_count()>=3])]:
        a=ratios(z,lambda x:x[10]==0)
        if group=='all':paired[kind]=a
        print(kind,group,'events',len(z),'seeds',len(a),'no_solo',sum(x[10]==0 for x in z),ci(a.values()))
    print('solo_possible,critical_exists',collections.Counter((x[10]>0,x[11]>0) for x in rows))
    sub=[x for x in rows if not x[10]]
    print('no_solo add_event,exact_score,critical>=2',sum(x[12] for x in sub),sum(x[13] for x in sub),sum(x[11]>=2 for x in sub))
    print('bundle sizes',collections.Counter(x[9] for x in rows),'final event',sum(x[-1] for x in rows))
common=paired['L'].keys()&paired['G'].keys()
print('G-L',len(common),ci(paired['G'][s]-paired['L'][s] for s in common))
print('both safe_solo,safe_minus',collections.Counter((x[15],x[16]) for x in events if x[4]=='L' and x[14]))
