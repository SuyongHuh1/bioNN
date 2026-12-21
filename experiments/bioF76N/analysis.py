import glob,csv,gzip,math,statistics as st,collections
counts=collections.Counter()
data=[]
trials=set()
def read(kind):
    k,*a=next(it);assert k==kind
    return a
def measure(arm):
    links={};inverse={}
    same=[];other=[];m=start;preserved=base&15&~m==0
    for h in range(1,17):
        j=rows[t+h]+4
        if arm=='Z':score,probe=z[j]
        else:
            if arm=='C':
                step,*pairs=map(int,read('D'));assert step==h
            num,s,v,end,*ed=read(arm)
            score=int(s);probe=float(v)
            assert int(num)==h and str(q) not in ed and len(ed)==len(set(ed))
            if h==1:assert (score,probe)==z[j]
            if arm=='P':schedule.append(ed)
            else:
                assert len(ed)==len(schedule[h-1])
                if arm=='C':
                    assert len(pairs)==2*len(ed)
                    match.extend(a==b for a,b in zip(pairs[::2],pairs[1::2]))
                    moved.extend(x!=y for x,y in zip(schedule[h-1],ed))
                for x,y in zip(schedule[h-1],ed):
                    assert links.setdefault(x,y)==y and inverse.setdefault(y,x)==x
                    counts[arm+'moves']+=1;counts[arm+'self']+=int(x==y)
            m=int(end);preserved &= base&15&~m==0
        wrong=(score>0)!=(seed%2^((j>>1)&1)^(j&1))
        raw=-math.expm1(-probe/16)
        (same if j==rows[t]+4 else other).append((raw,raw*wrong))
    keep=(base&15&~m)==0;gain=(m>>4).bit_count()>(base>>4).bit_count()
    a=dict(J=m.bit_count()/8,K=int(keep and gain),keep=int(keep),gain=int(gain),continuous=int(preserved))
    n=(base&15).bit_count()
    a['partial']=(m&base&15).bit_count()/n if n else None
    a['Bfinal']=(m>>4).bit_count()/4
    for i,name in enumerate('VW'):
        a[name]=sum(x[i] for x in same+other)
        a[name+'same']=st.mean(x[i] for x in same)
        a[name+'other']=st.mean(x[i] for x in other)
        a[name+'interaction']=a[name+'same']-a[name+'other']
    return a
for fn in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(fn,'rt') as stream:
        it=csv.reader(stream)
        for k,*a in it:
            assert k=='B'
            seed,typ,rev,base=map(int,a)
            seen=set()
            for r in range(4):
                trials.add((seed,typ,rev,r))
                b,key,order=read('R');rows=list(map(int,order))
                assert int(b)==r and order[:16] not in seen
                seen.add(order[:16])
                t,*ed=map(int,read('E'))
                if not ed:
                    assert t==16;counts['empty']+=1;continue
                q,w,start=map(int,read('Q'));assert q in ed
                z={};schedule=[];links={};inverse={}
                for j in range(4,8):
                    i,s,v=read('Z');assert int(i)==j;z[j]=(int(s),float(v))
                match=[];moved=[]
                result={k:measure(k) for k in 'ZPUC'}
                counts['mismatch']+=match.count(False)
                counts['noedit']+=int(not match)
                counts['identical_nonempty']+=int(bool(match) and not any(moved))
                counts['A0']+=int(not base&15)
                data.append((seed,all(match) and any(moved),result))
assert len(trials)==2048 and len(data)+counts['empty']==2048
assert {r[0] for r in trials}==set(range(54000,54128))
print(counts)
for group,items in [('exact',[x for x in data if x[1]]),('all',data)]:
    print(group,'seeds',len(set(x[0] for x in items)),'cases',len(items))
    if not items:continue
    print('metric P C U Z P-C low high P-U low high C-U low high')
    for key in data[0][-1]['P']:
        a=collections.defaultdict(list)
        for s,_,x in items:
            if x['P'][key] is not None:a[s].append([x[k][key] for k in 'PCUZ'])
        v=[[st.mean(col) for col in zip(*z)] for z in a.values()]
        out=[st.mean(col) for col in zip(*v)]
        for i,j in [(0,1),(0,2),(1,2)]:
            diff=[z[i]-z[j] for z in v]
            m=st.mean(diff);h=3.2*st.stdev(diff)/len(diff)**.5 if len(diff)>1 else float('nan')
            out.extend([m,m-h,m+h])
        print(key,*('%.7f'%x for x in out))
