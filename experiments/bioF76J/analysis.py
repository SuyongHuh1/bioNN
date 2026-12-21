import gzip,csv,glob,math,statistics as st,collections
counts=collections.Counter()
seeds=collections.defaultdict(set)
trials=set()
effects=collections.defaultdict(list)
def mark(key):
    counts[key]+=1;seeds[key].add(seed)
def ci(data):
    by=collections.defaultdict(list)
    for s,d in data:by[s].append(d)
    v=[st.mean(a) for a in by.values()]
    if len(v)<2:return [len(v),len(data)]
    m=st.mean(v);h=3.2*st.stdev(v)/len(v)**.5
    return [len(v),len(data),m,m-h,m+h]
with open('switches.csv','x') as h:
    w=csv.writer(h)
    w.writerow('seed type rev r t row q scoreF scoreX pF pX uniform editF editX'.split())
    for fn in sorted(glob.glob('seeds-*.csv.gz')):
        with gzip.open(fn,'rt') as file:
            it=csv.reader(file)
            for tag,*a in it:
                assert tag=='B'
                seed,typ,rev,base=map(int,a)
                seen=set()
                for r in range(4):
                    trials.add((seed,typ,rev,r))
                    row=next(it)
                    assert row[:2]==['R',str(r)] and row[3][:16] not in seen
                    seen.add(row[3][:16])
                    e=next(it)
                    assert e[0]=='E'
                    t,*ed=map(int,e[1:])
                    assert ed==sorted(set(ed)) and (t==16)==(not ed)
                    if not ed:mark('empty');continue
                    mark('bundle')
                    j=int(row[3][t+1]);label=(seed%2)^(j//2)^(j%2)
                    for edge in ed:
                        tag,*a=next(it)
                        assert tag=='Q'
                        q,old,new,A,B,f,o,x=map(int,a[:8])
                        pf,px,pc,F,X,C=map(float,a[8:14])
                        u,ef,ex,ec=map(int,a[14:])
                        assert q==edge and old*new==2
                        for p,prob,score,edit in [(pf,F,f,ef),(px,X,x,ex),(pc,C,x,ec)]:
                            assert abs((0 if (score>0)==label else -math.expm1(-p/16))-prob)<1e-14
                            assert (u/2**32<prob)==edit
                        mark('edits')
                        if A==B:
                            assert (f,pf,F,ef)==(x,px,X,ex)
                            mark('noReturn');continue
                        mark('return')
                        d=F-X
                        same=(f>0)==(x>0)
                        if f==x:mark('sameScore')
                        if same:mark('sameLabel')
                        if (f>0)!=label:mark('wrongF')
                        if pf==1:mark('saturatedF')
                        if abs(pf-px)>1e-7:mark('probeChange')
                        if abs(d)>1e-7:
                            mark('pChange')
                            mark('pUp' if d>0 else 'pDown')
                            if same:mark('pChangeSameLabel')
                            if f==x:mark('pChangeSameScore')
                        if ef:mark('editF')
                        if ex:mark('editX')
                        if ef!=ex:
                            mark('switch')
                            mark('on' if ef else 'off')
                            w.writerow([seed,typ,rev,r,t+1,j,q,f,x,F,X,u/2**32,ef,ex])
                        delta=A.bit_count()-B.bit_count()
                        for key,value in [('primary',d),('F',F),('X',X),('abs',abs(d)),('F-cut',F-C),('switch_diff',ef-ex),
                            ('arrival'+str((delta>0)-(delta<0)),d),('strong' if abs(new)>1 else 'weak',d),('type'+str(typ),d)]:
                            effects[key].append((seed,value))
assert len(trials)==4096
for k in sorted(counts):print(k,counts[k],len(seeds[k]))
print('metric seeds cases mean low high')
for k,a in effects.items():print(k,*ci(a))
print('expected switches',sum(v for s,v in effects['abs']))
