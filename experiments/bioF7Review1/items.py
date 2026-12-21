"""Post hoc, item-pooled descriptive decomposition using initial labels."""
import csv,gzip,glob,collections
initial={tuple(a[:3]):int(a[3]) for a in csv.reader(open('initial.csv'))}
assert len(initial)==512
C=collections.defaultdict(collections.Counter)
for f in glob.glob('seeds-*.csv.gz'):
    for r in csv.reader(gzip.open(f,'rt')):
        z=initial[tuple(r[:3])]
        A,B,a,b=map(int,r[4:8]);p=[int(c,16) for c in r[-1]]
        g=C[r[3]];new=A&~z
        for k,m in dict(start=z,old=z&A,oldHeld=z&A&a,new=new,newHeld=new&a,
                        lostDuringA=z&~A,allHeld=A&a,allA=A,Bearned=b&~B,Blost=B&~b).items():
            g[k]+=m.bit_count()
        g['newContinuous']+=sum(all(v & (1<<i) for v in p) for i in range(4) if new&(1<<i))
        g['jointNew']+=bool(new&a) and b.bit_count()>B.bit_count()
        g['strongNew']+=bool(new) and A.bit_count()>=3 and all(v==A for v in p) and b.bit_count()>B.bit_count() and int(r[11])>0
for k,g in C.items():
    assert g['start']==1024 and g['oldHeld']+g['newHeld']==g['allHeld']
    print(k,dict(g), 'new retention',g['newHeld']/g['new'])
