import glob,csv,collections
out=collections.defaultdict(collections.Counter)
for file in sorted(glob.glob('raw/*.csv')):
    edits=collections.defaultdict(list);snap={}
    for line in csv.reader(open(file)):
        if line[0]=='D':continue
        kind=line[0];s,t,r,k,h,*w=map(int,line[1:])
        key=t,r,h
        if kind=='E':
            assert len(edits[key])+1==k
            edits[key].append(w)
        if kind=='S':snap[key,k]=w
        if kind!='F':continue
        A,B,a,b,first,repeat,net,live,wa=w
        seq=edits[key]
        assert len(seq)==k
        m,n=A,B;cnt=collections.Counter();lost=0;step=0
        for j in range(k+1):
            if j:
                at,row,q,m1,n1=seq[j-1]
                assert at>step and at<=128 and not (n>>row&1)
                step=at;cnt[q]+=1
                m,n=m1,n1
                if m!=A and not lost:lost=j
            if A.bit_count()>=3 and j in (0,1,2,4,8,16,32):
                z=snap[key,j]
                assert z[:9]==[step,A,B,m,n,lost,j-len(cnt),sum(v%2 for v in cnt.values())]
                assert sum(int((v>0)==bool(r^(i//2)^(i%2)))<<i for i,v in enumerate(z[-4:]))==m
        assert [a,b,first,repeat,net]==[m,n,lost,k-len(cnt),sum(v%2 for v in cnt.values())]
        if A.bit_count()<3:continue
        out[h].update(dict(eligible=1,kept=not lost,strong=not lost and b.bit_count()>B.bit_count() and live>0,first=lost==1,later=lost>1,never=k==0,keptMoving=not lost and k>0))
for row in csv.DictReader(open('final.csv')):
    v=out[int(row['arm'])]
    for name in ['eligible','kept','strong']:assert int(row[name])==v[name]
    print(row['arm'],dict(v))
