import collections,glob,csv,gzip,statistics as st
import numpy as np
stats=collections.Counter()
seeds=collections.defaultdict(set)
trials=set();paired=[];lags=[];direction=collections.Counter()
def read(it,kind):
    a=next(it);assert a[0]==kind
    return list(map(int,a[1:]))
def first(z):return (z&-z).bit_length()-1
def outcome(m):
    return np.array([m.bit_count()/8,(base&15&~m)==0 and (m>>4).bit_count()>(base>>4).bit_count()],float)
def mark(k):
    stats[k]+=1;seeds[k].add(seed)
for fn in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(fn,'rt') as f:
        it=csv.reader(f)
        for k,*a in it:
            assert k=='B'
            seed,typ,rev,base=map(int,a)
            seen=set()
            for r in range(4):
                trials.add((seed,typ,rev,r))
                h=next(it);assert h[0]=='R' and int(h[1])==r and h[-1][:16] not in seen
                seen.add(h[-1][:16])
                t,*ed=read(it,'E')
                if not ed:
                    assert t==16
                    mark('empty');continue
                mark('bundle')
                full=read(it,'P')
                assert full[0]==-1 and len(full)==18+len(ed)
                groups=collections.defaultdict(list)
                for n,q in enumerate(ed):
                    u,src,d,old,new,*v=read(it,'Q')
                    assert u==q and len(v)==28 and d in (1,2,3) and old*new==2
                    minus=read(it,'P')
                    assert minus[0]==q and len(minus)==19
                    post=sender=ret=changed=False
                    delta=0
                    for j in range(4):
                        y,z,s,b,p,o,c=v[7*j:7*j+7]
                        label=(seed%2)^(j>>1)^(j&1)
                        assert ((p>0)==label)==bool(full[1]&(16<<j))
                        assert ((o>0)==label)==bool(minus[1]&(16<<j))
                        if y!=z:post=True
                        if s!=b:
                            assert y!=z and first(s^b)>first(y^z)
                            sender=True
                        visible=(1<<(22-d))-1
                        if (s^b)&visible:
                            ret=True
                            mark('return_row')
                            lags.append(first(s^b)+d-first(y^z))
                            delta+=(s&visible).bit_count()-(b&visible).bit_count()
                        else:assert c==p
                        if p!=c:mark('score_row')
                        if (p>0)!=(c>0):
                            changed=True;mark('decision_row')
                    mark('edits')
                    if sender:mark('sender')
                    if changed:mark('decision')
                    g='R' if ret else ('C' if post else 'silent')
                    mark(g);mark(str(typ)+'_'+g)
                    if ret:
                        direction[('stronger' if abs(new)>abs(old) else 'weaker','exc' if new>0 else 'inh',int(np.sign(delta)))]+=1
                        mark('arrivals_'+str(int(np.sign(delta))))
                    groups[g].append([full[18+n]==0,*(outcome(full[17])-outcome(minus[17]))])
                if groups['R'] and groups['C']:
                    paired.append((seed,np.array([np.mean(groups[j],0) for j in 'RC'])))
assert len(trials)==2048 and stats['empty']+stats['bundle']==2048
for k in sorted(stats):print(k,stats[k],len(seeds[k]))
print('direction',direction)
if lags:print('lag min median max',min(lags),st.median(lags),max(lags))
pool=collections.defaultdict(list)
for seed,a in paired:pool[seed].append(a)
print('mixed bundles',len(paired),'seeds',len(pool))
if len(pool)>1:
    z=np.stack([np.mean(a,0) for a in pool.values()])
    for i,name in enumerate(['stable','J_full-minus','K_full-minus']):
        diff=z[:,0,i]-z[:,1,i];w=3.2*diff.std(ddof=1)/len(diff)**.5
        print(name,'R C diff low high',*np.round([*z[:,:,i].mean(0),diff.mean(),diff.mean()-w,diff.mean()+w],7))
