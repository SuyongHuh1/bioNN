import csv,statistics as st,math
groups={}
for row in csv.DictReader(open('spacing.csv')):
    a,i=int(row['arm']),int(row['seed'])
    assert row['mode']=='K'
    final=int(row['final'])
    groups[a,i]=dict(total=final.bit_count(),early=(final&127).bit_count()*100/7,last3=(final>>18).bit_count()*100/3,firstPct=int(row['first']).bit_count()*100/21,lastPct=int(row['last']).bit_count()*100/21,updates=int(row['writes'])+int(row['deleted']))
assert len(groups)==2000
with open('interval.txt','w') as f,open('intervalDiff.txt','w') as g:
    print('arm',*groups[0,23001],file=f)
    print('full minus metric delta lower upper',file=g)
    for a,name in enumerate(['adjacent','triple','full','random']):
        r=[groups[a,i] for i in range(23001,23501)]
        print(name,*(round(st.mean(v[k] for v in r),4) for k in r[0]),file=f)
        for k in r[0]:
            x=[groups[2,i][k]-groups[a,i][k] for i in range(23001,23501)]
            m=st.mean(x);w=1.96*st.stdev(x)/math.sqrt(500)
            print('full',name,k,*(round(v,4) for v in (m,m-w,m+w)),file=g)
