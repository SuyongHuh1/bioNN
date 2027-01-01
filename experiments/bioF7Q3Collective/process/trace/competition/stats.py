import csv, math, collections
data=collections.defaultdict(list)
def mean(x):return sum(x)/len(x)
with open('paths.csv') as f:
    rd=csv.reader(f);h=next(rd)
    for seed,k,t,m,l,*x in rd:
        n=6 if k=='2' else 4
        vals=list(map(int,x))
        assert not (int(k)>0 and vals[1]) and vals[4]<=vals[5] and vals[4]<=vals[3]
        data[k,m,l,t].append([100*a/b for a,b in zip(vals,[1,1,1,n*3,n*3,n*3,n*3,n,n*3,1,n*3,n*3])])
with open('paths.txt','w') as f,open('delta.txt','w') as g:
    print('kind mask loss type',*h[5:],file=f)
    print('kind mask loss type metric diff_pp low high',file=g)
    for (k,m,l,t),rows in data.items():
        assert len(rows)==500
        print(k,m,l,t,*(round(mean(v),3) for v in zip(*rows)),file=f)
        if t=='H':continue
        for label,x,a in zip(h[5:],zip(*rows),zip(*data[k,m,l,'H'])):
            diff=[i-j for i,j in zip(x,a)]
            d=mean(diff);r=1.96*math.sqrt(sum((i-d)**2 for i in diff)/(500*499))
            print(k,m,l,t,label,*(round(b,3) for b in [d,d-r,d+r]),file=g)
assert len(data)==228
