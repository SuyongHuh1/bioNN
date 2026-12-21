"""All conditions, all steps. Event counts pooled separately from seed contrasts."""
import glob,gzip,csv,math,statistics as st
from collections import Counter,defaultdict
D=defaultdict(dict);seq={};counts=defaultdict(Counter)
pc=int.bit_count
for file in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(file,'rt') as f:
        it=csv.reader(f)
        for tag,s,t,r,a,init in it:
            assert tag=='S';key=int(s),int(t),int(r)
            assert a not in D[key]
            m=best=int(init);c=Counter();order=[];seen=m
            for h in range(1,129):
                tag,j,*v=next(it);j=int(j);b=1<<j;order.append(j)
                assert bool(m&b)==(tag=='C')
                if tag=='E':
                    reach,n,raw,p,end,*ed=map(int,v)
                    assert 0<=p<16 and reach in [0,1] and (reach or n==0)
                    assert len(set(ed))==len(ed)<=n and (not raw or raw==len(ed))
                    assert (raw==len(ed) if a=='N' else bool(n)==bool(ed))
                    reject=(a=='G' and bool(m&~p)) or (a=='D' and pc(m)>pc(p))
                    assert end==(m if reject else p) and (ed or m==p)
                    c['errors']+=1
                    c['noBack' if not reach else 'noCandidate' if not n else 'miss' if not raw else 'natural']+=1
                    c['proposed']+=len(ed);c['rejected']+=reject
                    if ed:
                        c['bundles']+=1;c['multi']+=len(ed)>1
                        c['neutral']+=p==m;c['swap']+=p!=m and pc(p)==pc(m)
                        c['up']+=pc(p)>pc(m);c['down']+=pc(p)<pc(m)
                        c['proposalFix']+=bool(p&b);c['proposalLoss']+=pc(m&~p)
                        c['fixWithLoss']+=bool(p&b and m&~p)
                        c['accepted']+=not reject
                        c['edits']+=len(ed)*(not reject)
                        c['fix']+=bool(end&b);c['refix']+=bool(end&b&seen)
                        c['otherGain']+=pc(end&~m&~b);c['loss']+=pc(m&~end)
                    seen|=end;m=end
                else:assert tag=='C' and not v
                if pc(m)>pc(best):best=m
                if h%32==0:c['at'+str(h)]=pc(m)/4
            assert all(sorted(order[k:k+4])==list(range(4)) for k in range(0,128,4))
            assert seq.setdefault(key,(init,order))==(init,order)
            assert pc(m)-pc(int(init))==c['fix']+c['otherGain']-c['loss']
            assert c['bundles']==c['neutral']+c['swap']+c['up']+c['down']
            c.update(dict(initial=pc(int(init))/4,best=pc(best)/4,final=pc(m)/4,perfect=int(m==15),three=int(pc(m)>=3),fell=int(pc(m)<pc(best)),noEdits=int(c['edits']==0)))
            D[key][a]=c;counts[a].update(c)
assert set(D)=={(s,t,r) for s in range(59000,59128) for t in [0,5] for r in range(2)}
assert all(set(v)==set('NOGD') for v in D.values())
print('means N O G D')
for k in 'initial at32 at64 at96 final best perfect three fell noEdits proposed edits'.split():
    print(k,*(counts[a][k]/len(D) for a in 'NOGD'))
print('totals N O G D')
for k in 'perfect errors noBack noCandidate miss natural bundles multi neutral swap up down proposalFix fixWithLoss proposalLoss rejected accepted proposed edits fix refix otherGain loss'.split():
    print(k,*(counts[a][k] for a in 'NOGD'))
for k in ['final','perfect','best']:
    for a,b in ['ON','GO','DO','DG','GN','DN']:
        dif=[st.mean(D[s,t,r][a][k]-D[s,t,r][b][k] for t in [0,5] for r in range(2)) for s in range(59000,59128)]
        m=st.mean(dif);h=3.2*st.stdev(dif)/len(dif)**.5
        print(k,a+b,m,m-h,m+h,'nonzero',sum(x!=0 for x in dif))
