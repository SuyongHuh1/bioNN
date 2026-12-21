from pathlib import Path
import csv,math
tested=rows=0
for path in sorted(Path('raw').glob('*.csv')):
    records=list(csv.reader(open(path)))
    states={tuple(r[2:4]):r for r in records if r[0]=='S'}
    with path.with_suffix('.edges').open() as fp:
        data=csv.reader(fp)
        for r in records:
            if r[0]!='R':continue
            h,k,m,n=map(int,r[4:8])
            a,b,first=map(int,r[10:13])
            target=int(states[tuple(r[2:4])][9+h])
            assert not (b>>target&1)
            if m==0:
                rows+=1;tested+=n
                agg=[[0]*14 for _ in range(3)]
                prev=-1
                for _ in range(n):
                    q,hit,ans,out,group,win=map(int,next(data))
                    assert prev<q<4096;prev=q
                    aa=ans%16;bb=ans>>4
                    assert (group%2)==(hit>>(4+target)&1)
                    assert not ((ans^(a+16*b))&~hit)
                    assert out or a==aa
                    da=aa.bit_count()-a.bit_count();db=bb.bit_count()-b.bit_count()
                    joint=aa==a and db>0
                    vals=[1,joint,da<0,12.5*(da+db),db>0,db<0,aa!=a,joint and not first,out>0,hit%16>0,bb>>target&1,da+db>0,da+db<0]
                    for j,inc in enumerate([1,win,group%2]):
                        if inc:agg[j]=[x+y for x,y in zip(agg[j],vals)]
            if m in [0,3,4]:
                z=agg[[0,3,4].index(m)]
                assert z[0]==float(r[9])
                if not z[0]:z=agg[0]
                assert all(math.isclose(x/z[0],float(y),abs_tol=1e-10) for x,y in zip(z[1:],r[13:25],strict=True))
        assert next(data,None) is None
print(rows,'strata,',tested,'candidates. C0 C3 C4 outcome audit passed.')
