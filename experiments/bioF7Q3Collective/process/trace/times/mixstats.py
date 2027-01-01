import csv,collections
groups=collections.defaultdict(list)
with open('mix.csv') as f:
    r=csv.reader(f);next(r)
    for seed,t,m,l,*x in r:
        v=list(map(int,x))
        groups[t,m,l].append([100*a/b for a,b in zip(v,[84,28,2592,2592,2592,v[-1]])])
assert len(groups)==126
with open('mix.txt','w') as f:
    print('type mask loss event relation final path agree rare',file=f)
    for (t,m,l),rows in groups.items():
        assert len(rows)==500
        print(t,m,l,*(round(sum(x)/500,3) for x in zip(*rows)),file=f)
print('rows unequal to A',sum(x!=y for (t,m,l),rows in groups.items() for x,y in zip(rows,groups['A',m,l])))
