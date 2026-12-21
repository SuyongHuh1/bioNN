import csv,gzip,glob,statistics as st,math
from collections import Counter,defaultdict
arms='NXABCDEFRH'
rules=dict(zip(arms,[(0,0),(100,0),(50,0),(75,0),(75,10),(75,25),(75,50),(75,75)]))
pairs='XR XN RN AN BN CH CN DN EN FN BC BD BE BF'.split()
D=defaultdict(dict)
order={}
noise={}
for path in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(path,'rt') as file:
        it=csv.reader(file)
        for tag,s,t,r,a,start in it:
            key=int(s),int(t),int(r)
            assert tag=='S' and a not in D[key]
            c=Counter()
            seq=[]
            m=int(start)
            if a in 'RH':
                ref=D[key]['X' if a=='R' else 'C']
                den,num=ref['n'],ref['veto']
            for h in range(128):
                tag,j,*data=next(it)
                j=int(j);seq.append(j)
                assert tag in ('C','E','Z') and bool(m&(1<<j))==(tag=='C')
                if tag!='E':
                    assert not data
                    c['empty']+=tag=='Z'
                    continue
                p,v,u,*ids=map(int,data)
                assert ids and len(set(ids))==len(ids) and all(0<=q<4096 for q in ids)
                assert 0<=p<16 and v in (0,1)
                damage=bool(m&~p)
                useful=not damage and p!=m
                if a in 'RH':
                    if c['n']<den:
                        assert u==-1
                        c['prefix']+=v
                    else:
                        assert 0<=u<2**31 and v==(u*den<num*2**31)
                else:
                    assert noise.setdefault((key,h),u)==u and 0<=u<2**31
                    assert v==(100*u<rules[a][0 if damage else 1]*2**31)
                c['n']+=1;c['veto']+=v;c['applied']+=1-v;c['lines']+=(1-v)*len(ids)
                c['damage']+=damage;c['hit']+=v*damage;c['fp']+=v*(not damage)
                c['useful']+=useful;c['blocked']+=v*useful
                if not v:
                    c['lost']+=(m&~p).bit_count()
                    c['gain']+=(p&~m).bit_count()
                    m=p
            assert order.setdefault(key,(start,seq))==(start,seq)
            assert all(sorted(seq[i:i+4])==[0,1,2,3] for i in range(0,128,4))
            if a in 'RH':
                assert 0<=num-c['prefix']<=max(0,den-c['n'])
                c['short']=int(c['n']<den);c['long']=int(c['n']>den)
                c['absGap']=abs(c['veto']-num)
            assert c['gain']-c['lost']==m.bit_count()-int(start).bit_count()
            c['final']=m.bit_count()/4;c['perfect']=int(m==15)
            D[key][a]=c
seeds=range(63000,63128)
assert set(D)=={(s,t,r) for s in seeds for t in [0,5] for r in [0,1]}
assert all(set(g)==set(arms) for g in D.values())
print('arm final_pct perfect empty n veto applied lines damage hit fp useful blocked gain lost short long absGap')
for a in arms:
    z=sum((g[a] for g in D.values()),Counter())
    print(a,z['final']*100/512,*(z[k] for k in 'perfect empty n veto applied lines damage hit fp useful blocked gain lost short long absGap'.split()))
for metric in ['final','perfect']:
    for a,b in pairs:
        vals=[25*sum(D[s,t,r][a][metric]-D[s,t,r][b][metric] for t in [0,5] for r in [0,1]) for s in seeds]
        m=st.mean(vals);h=3.2*st.stdev(vals)/math.sqrt(128)
        print(metric,a+b,m,m-h,m+h,sum(x!=0 for x in vals))
