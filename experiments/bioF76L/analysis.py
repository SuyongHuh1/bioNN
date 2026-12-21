import collections,csv,glob,gzip,math,statistics as st
metrics=collections.defaultdict(lambda:collections.defaultdict(list))
count=collections.Counter()
trials=set()
anyseeds=set()
def record(k,v):metrics[k][seed].append(float(v))
def get(k):
    name,*a=next(it)
    assert k==name
    return list(map(int,a))
def measure(mode,h,j,qs):
    k,b,m,*a=next(it)
    assert k==mode and int(b)==h
    label=seed%2^((j>>1)&1)^(j&1)
    wrong=(int(m)>0)!=label
    a=collections.deque(a)
    result={}
    for q in qs:
        A,p,O=int(a.popleft()),float(a.popleft()),int(a.popleft())
        raw=-math.expm1(-p/16)
        norm=raw*wrong
        if O==-1:O=A;diff=0.;both=wrong
        else:
            assert A!=O
            c,px=int(a.popleft()),float(a.popleft())
            miss=(c>0)!=label
            diff=norm+math.expm1(-px/16)*miss
            both=wrong and miss
        result[q]=(A,O,norm,raw,diff,both)
    moves=list(map(int,a))
    assert moves==sorted(set(moves)) and (wrong or not moves)
    return result,moves
def outcome(m):
    p=base&15&~m==0;b=(m>>4).bit_count()>(base>>4).bit_count()
    return (m.bit_count()/8,p,b,p and b)
def sign(x):return int(x>1e-7)-int(x< -1e-7)
def compare(q,z,p,f,ends,split):
    count['edges']+=1
    count['split']+=split
    for k,vals in zip('ZPF',[z,p,f]):
        dif=[v[4] for v in vals]
        hit=[i for i,v in enumerate(dif) if sign(v)]
        count[k+'_hits']+=len(hit)
        count[k+'_active']+=bool(hit)
        count[k+'_returns']+=sum(v[0]!=v[1] for v in vals)
        if len(hit)>=2:
            count[k+'_repeat']+=1
            count[k+'_single']+=len({seq[i] for i in hit})==1
            record(k+'_ratio',abs(sum(dif))/sum(map(abs,dif)))
            if k=='P':
                same=sum(sign(z[i][4])==sign(dif[i]) for i in hit)
                record('P_hits_matched_by_Z',same/len(hit))
                count['P_repeat_hits']+=len(hit)
                count['matched_hits']+=same
        record(k+'_p',sum(v[2] for v in vals))
        record(k+'_raw',sum(v[3] for v in vals))
    for ix,name in [(0,'arrival'),(2,'probability'),(4,'feedback')]:
        changed=[(a,b) for a,b in zip(z,p) if abs(a[ix]-b[ix])>1e-7]
        count[name+'_changes']+=len(changed)
        count[name+'_edges']+=bool(changed)
        if ix==4 and changed:
            anyseeds.add(seed)
            count['all_wrong_edges']+=any(a[5] and b[5] for a,b in changed)
            count['all_wrong_changes']+=sum(a[5] and b[5] for a,b in changed)
            witnesses.add(seed)
    if any(sign(a[4]) for a in p+z):
        a,b=[sum(abs(v[4]) for v in row) for row in (p,z)]
        record('abs_d_P',a);record('abs_d_Z',b);record('abs_d_P-Z',a-b)
        count['only_P']+=a>1e-7 and not any(sign(v[4]) for v in z)
        count['only_Z']+=b>1e-7 and not any(sign(v[4]) for v in p)
    record('opportunity_P-Z',sum(a[2]-b[2] for a,b in zip(p,z)))
    record('ungated_P-Z',sum(a[3]-b[3] for a,b in zip(p,z)))
    for name,(a,b,c) in zip(['J','keep','gain','K'],zip(*map(outcome,ends))):
        for suffix,v in zip(['Z','P','F','P-F'],[a,b,c,b-c]):record(name+'_'+suffix,v)

witnesses=set()
for fn in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(fn,'rt') as stream:
        it=csv.reader(stream)
        for tag,*a in it:
            assert tag=='B'
            seed,typ,rev,base=map(int,a)
            seen=set()
            for r in range(4):
                trials.add((seed,typ,rev,r))
                R=next(it)
                assert R[:2]==['R',str(r)] and R[3][:16] not in seen
                seen.add(R[3][:16])
                t,*ed=get('E')
                if not ed:assert t==16;count['empty']+=1;continue
                count['bundles']+=1
                seq=[int(j)+4 for j in R[3][t+1:t+17]]
                iz,=get('I')
                ref={j:measure('Z',j,j,ed)[0] for j in range(4,8)}
                natural=[];splits={}
                for h,j in enumerate(seq,1):
                    row,moved=measure('F',h,j,ed)
                    natural.append(row)
                    for q in moved:
                        if q in ed:splits.setdefault(q,h)
                assert natural[0]==ref[seq[0]]
                final,n=get('Y');assert n==len(splits)
                locked={}
                for q,h in splits.items():
                    assert get('L')==[q,h]
                    p=[x[q] for x in natural[:h]]
                    for b in range(h+1,17):
                        row,moves=measure('P',b,seq[b-1],[q]);assert q not in moves
                        p.append(row[q])
                    locked[q]=(p,get('Y')[0])
                for q in ed:
                    f=[x[q] for x in natural]
                    p,y=locked.get(q,(f,final))
                    compare(q,[ref[j][q] for j in seq],p,f,(iz,y,final),q in splits)
assert len(trials)==2048
print(count)
print('feedback seeds',len(anyseeds))
print('metric seeds cases mean low high')
for name,pool in metrics.items():
    v=[st.mean(x) for x in pool.values()]
    m=st.mean(v);w=3.2*st.stdev(v)/len(v)**.5
    print(name,len(v),sum(map(len,pool.values())),*('%.8f'%x for x in (m,m-w,m+w)))
with open('witnesses.txt','x') as out:print(*sorted(witnesses),file=out)
