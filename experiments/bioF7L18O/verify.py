"""No LP, NumPy or SymPy. Reconstruct original integer rows and check certificates."""
import csv,json,lzma,struct,itertools
from collections import Counter,defaultdict
from pathlib import Path
def read(n):return list(csv.DictReader(open('../bioF7L18N/'+n+'.csv')))
def save(name,rows):
    with open(name+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)
def dot(x,w):return sum(a*b for a,b in zip(x,w))
with lzma.open('certificates.json.xz','rt') as f:cert=json.load(f)
rows=[];coll=[];examples=[]
for s in range(89030,89034):
    prior={'R':float(r['reset']) for r in read('seeds') if int(r['seed'])==s and r['arm']=='R'}
    prior.update({'S'+r['p']:float(r['S_own']) for r in read('repetitions') if int(r['seed'])==s and r['S_step']=='4096'})
    prior.update({'M'+r['fold']:float(r['seen']) for r in read('folds') if int(r['seed'])==s and r['arm']=='M'})
    raw=lzma.decompress(Path('../bioF7L18M',str(s)+'.xz').read_bytes())
    ids=struct.unpack_from('<32H',raw,512)
    internal=sum(1<<i for i,b in enumerate(raw[:512]) if not b)
    targets={int(v[3]):v[4] for v in csv.reader(open('../bioF7L18L/features.csv')) if v[:3]==['scene',str(s),'0'] and int(v[3])<16}
    assert len(targets)==16 and all(y.count('1')==4 for y in targets.values())
    def spike(i,t):return int.from_bytes(raw[576+(46*i+t)*64:576+(46*i+t+1)*64],'little')
    rd=sum(1<<i for i in ids)
    ras=[tuple(spike(i,t)&rd for t in range(38,46)) for i in range(528)]
    Z=[tuple(sum((r>>k)&1 for r in rr) for k in ids)+(8,) for rr in ras]
    def counts(i):
        rr=[spike(i,t)&internal for t in range(38,46)]
        return bytes(sum((r>>k)&1 for r in rr) for k in range(512))
    totals=[counts(i) for i in range(528)]
    for name,accuracy in prior.items():
        ps=[32] if name=='R' else [int(name[1:])] if name[0]=='S' else [i for i in range(32) if (i//4)%2==int(name[1])]
        index=[16*p+j for p in ps for j in range(16)]
        X=[Z[i] for i in index];Y=[targets[i%16] for i in index]
        groups=defaultdict(list)
        for i,x in enumerate(X):groups[x].append(i)
        conflicted=set();alias=0
        for group in groups.values():
            counts=Counter(Y[i] for i in group)
            if len(counts)==1:continue
            conflicted.update(group)
            alias+=len(group)-max(counts.values())
            for i,j in itertools.combinations(group,2):
                if Y[i]==Y[j]:continue
                a,b=index[i],index[j]
                coll.append(dict(seed=s,case=name,i=i,j=j,pi=a//16,ji=a%16,pj=b//16,jj=b%16,
                    yi=Y[i],yj=Y[j],sameReadRaster=int(ras[a]==ras[b]),sameInternalCounts=int(totals[a]==totals[b]),
                    sameInternalRaster=int(all((spike(a,t)^spike(b,t))&internal==0 for t in range(38,46)))))
        c=cert.pop(f'{s}/{name}');used=set();extra=0
        if 'weights' in c:
            W=c['weights'];assert len(W)==8 and not alias
            assert all(len(w)==33 and all(type(v)==int for v in w) for w in W)
            for x,y in zip(X,Y):
                v=[dot(x,w) for w in W]
                assert min(q for q,h in zip(v,y) if h=='1')-max(q for q,h in zip(v,y) if h=='0')>=1
            status='YES'
        elif c.get('proofs'):
            status='NO'
            for k,proof in enumerate(c['proofs']):
                A=[[0]*33 for _ in range(8)];support=set()
                assert proof
                for i,a,b,n in proof:
                    assert all(type(q)==int for q in (i,a,b,n)) and 0<=i<len(Y) and 0<=a<8 and 0<=b<8 and n>0
                    assert Y[i][a]=='1' and Y[i][b]=='0'
                    support.add(i)
                    for h,x in enumerate(X[i]):
                        A[a][h]+=x*n;A[b][h]-=x*n
                assert not any(map(any,A)) and used.isdisjoint(support)
                used.update(support);extra+=int(support.isdisjoint(conflicted))
                if len(proof)<=5:examples.append((s,name,k,proof))
        else:status='UNKNOWN'
        packs=len(c.get('proofs',[]))
        lower=max(packs,alias+extra)
        upper=100*(len(X)-lower)/len(X)
        assert accuracy<=upper
        rows.append(dict(seed=s,case=name,n=len(X),status=status,unique=len(groups),aliasErrors=alias,
            disjoint=packs,minErrors=lower,upper=upper,trained=accuracy))
assert not cert and len(rows)==140
save('cases',rows);save('collisions',coll)
for arm in 'RSM':
    g=[r for r in rows if r['case'][0]==arm]
    print(arm,len(g),Counter(r['status'] for r in g),'alias cases',sum(r['aliasErrors']>0 for r in g))
    print('mean lower, upper, observed',*[sum(r[k] for r in g)/len(g) for k in ('minErrors','upper','trained')])
    for s in range(89030,89034):
        h=[r for r in g if r['seed']==s]
        print(s,'YES',sum(r['status']=='YES' for r in h),'alias',sum(r['aliasErrors']>0 for r in h),'mean upper',sum(r['upper'] for r in h)/len(h))
    a=[r for r in coll if r['case'][0]==arm]
    print('conflicting pairs, same 32, same 504',len(a),sum(r['sameReadRaster'] for r in a),sum(r['sameInternalRaster'] for r in a))
    print('cross history pairs, same 504 counts',sum(r['pi']!=r['pj'] for r in a),sum(r['sameInternalCounts'] for r in a))
print('short nonduplicate proofs', [e for e in examples if len(e[-1])>2][:2])
