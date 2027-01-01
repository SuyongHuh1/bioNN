import csv,sys,collections
z=collections.defaultdict(list)
for path in sys.argv[1:]:
    for row in csv.DictReader(open(path)):
        v=list(row.values()); z[tuple(v[1:7])].append(list(map(int,v[7:])))
print('mode groups gain n order dt N initial fired immediate rest5 target other direct old_pct')
for k,rows in sorted(z.items()):
    sums=list(map(sum,zip(*rows)));sums[1]=sum(r[1]>0 for r in rows)
    sums[-1]=round(sums[-1]/len(rows)/.72,3)
    print(*k,len(rows),*sums)
