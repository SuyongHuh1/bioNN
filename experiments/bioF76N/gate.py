"""Post hoc symmetric product decomposition of W. Not a causal mediation test."""
import csv,gzip,glob,math,statistics as st,collections
groups=[collections.defaultdict(list) for _ in range(2)]
for f in sorted(glob.glob('seeds-*.csv.gz')):
    for k,*a in csv.reader(gzip.open(f,'rt')):
        if k=='B':s=int(a[0])
        if k=='R':rows=list(map(int,a[2]))
        if k=='E':t=int(a[0])
        if k=='Q':p=[];c=[];ok=True;d=[]
        if k=='D':ok &= a[1::2]==a[2::2]
        if k not in ('P','C'):continue
        i=int(a[0])
        e=int((int(a[1])>0)!=(s%2^(rows[t+i] in [1,2])))
        v=-math.expm1(-float(a[2])/16)
        if k=='P':
            p.extend(a[4:]);d.append((v,e));continue
        c.extend(a[4:])
        x,y=d[i-1]
        d[i-1]=((x+v)*(y-e)/2,(x-v)*(y+e)/2,x*y-v*e)
        if i==16:
            row=list(map(sum,zip(*d)))
            assert abs(sum(row[:2])-row[2])<1e-10
            groups[1][s].append(row)
            if ok and p!=c:groups[0][s].append(row)
for name,g in zip(['exact','all'],groups):
    print(name,'gate, probability, total')
    for v in zip(*[list(map(st.mean,zip(*l))) for l in g.values()]):
        m=st.mean(v);h=3.2*st.stdev(v)/len(v)**.5
        print(m,m-h,m+h)
