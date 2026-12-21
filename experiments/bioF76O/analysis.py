import math,statistics as st,csv,glob,gzip,collections
cases=[];counts=collections.Counter();trials=set()
def read(tag):
    k,*a=next(it);assert k==tag
    return a
def measure(mode):
    m,*a=read(mode);m=int(m)
    if mode=='Z':assert m==z
    v=[];e=[]
    for i in range(4):
        s=int(a[2*i]);p=float(a[2*i+1])
        assert 0<=p<=1 and bool(m&(16<<i))==((s>0)==(seed%2^(i>>1)^(i&1)))
        v.append(-math.expm1(-p/16));e.append(int(not m&(16<<i)))
    keep=int(not (z&15&~m));gain=int((m>>4).bit_count()>(z>>4).bit_count())
    def part(b):return (m&b&15).bit_count()/(b&15).bit_count() if b&15 else None
    return dict(gain=gain,J=m.bit_count()/8,K=keep*gain,V=st.mean(v),W=st.mean(x*y for x,y in zip(v,e)),keep=keep,partial=part(z),basekeep=int(not(base&15&~m)),basepart=part(base),B=(m>>4).bit_count()/4,trigger=1-e[j]),v,e
for path in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(path,'rt') as f:
        it=csv.reader(f)
        for tag,*b in it:
            assert tag=='B'
            seed,typ,rev,base=map(int,b);seen=set()
            for r in range(4):
                trials.add((seed,typ,rev,r))
                rr,key,rows=read('R');assert int(rr)==r and rows[:16] not in seen
                seen.add(rows[:16]);t,*first=map(int,read('E'))
                if not first:
                    assert t==16;counts['empty']+=1;continue
                q,w,z=map(int,read('Q'));assert q in first
                h,*P=map(int,read('H'))
                if not P:
                    assert h==17;counts['no_followup']+=1;continue
                j=int(rows[t+h]);assert not z&(16<<j)
                C=[];U=[]
                for i in P:
                    p,c,u,weight,x,y,l=map(int,read('D'))
                    assert p==i and x==y and (p==c)==(p==u)
                    assert p==c or (c not in P and u not in P)
                    C.append(c);U.append(u)
                for a in (P,C,U):assert len(set(a))==len(P) and q not in a
                n=len(set(C)-set(P));counts['edits']+=len(P);counts['replaced']+=n
                d={k:measure(k) for k in 'ZPCU'}
                if not n:
                    assert d['P']==d['C']==d['U'];counts['none']+=1;continue
                counts['eligible_edits']+=len(P)
                vals={k:a[0] for k,a in d.items()}
                _,x,e=d['P'];_,y,f0=d['C']
                gate=st.mean((a+b)*(c-d0)/2 for a,b,c,d0 in zip(x,y,e,f0))
                prob=st.mean((a-b)*(c+d0)/2 for a,b,c,d0 in zip(x,y,e,f0))
                assert abs(gate+prob-vals['P']['W']+vals['C']['W'])<1e-12
                cases.append((seed,n==len(P),vals,gate,prob))
assert trials=={(s,t,v,r) for s in range(55000,55128) for t in (0,5) for v in range(2) for r in range(4)}
assert len(cases)+sum(counts[k] for k in ('empty','no_followup','none'))==2048
print(counts)
def ci(a):
    m=st.mean(a);h=3.2*st.stdev(a)/math.sqrt(len(a)) if len(a)>1 else math.inf
    return [m,m-h,m+h]
def show(name,vals):print(name,*('%.9f'%x for x in vals))
for group,g in [('primary',cases),('full',[x for x in cases if x[1]])]:
    print(group,len(set(x[0] for x in g)),len(g))
    if not g:continue
    print('metric P C U Z P-C low high P-U low high Nseeds Ncases')
    for key in g[0][2]['P']:
        pool=collections.defaultdict(list)
        for s,_,v,_,_ in g:
            if v['P'][key]!=None:pool[s].append([v[k][key] for k in 'PCUZ'])
        rows=[list(map(st.mean,zip(*l))) for l in pool.values()]
        show(key,list(map(st.mean,zip(*rows)))+ci([a-b for a,b,c,d in rows])+ci([a-c for a,b,c,d in rows])+[len(rows),sum(map(len,pool.values()))])
    for i,name in [(3,'gate_PC'),(4,'prob_PC')]:
        pool=collections.defaultdict(list)
        for row in g:pool[row[0]].append(row[i])
        show(name,ci([st.mean(l) for l in pool.values()]))
