"""Independent mask reconstruction and paired descriptive scale comparisons."""
import csv,glob,collections,statistics
summary={(int(r['N']),int(r['K']),int(r['L'])):r for r in csv.DictReader(open('summary.csv'))}
d=collections.defaultdict(dict)
for path in glob.glob('raw/*.csv'):
    n,k,s=map(int,path[4:-4].split('-'))
    rows=list(csv.reader(open(path)))
    assert len(rows)==20*k
    for j in range(0,len(rows),k):
        group=rows[j:j+k]
        a=int(group[0][10])
        r=group[-1]
        t,v,l=map(int,r[3:6])
        assert all(list(map(int,z[:7]))==[s,n,k,t,v,l,p] for p,z in enumerate(group))
        correct=sum(bin(int(x)).count('1') for x in r[10:10+k])
        continuous=all(int(m,16)==a for z in group[1:] for m in z[-1])
        eligible=a in (7,11,13,14,15)
        strong=eligible and continuous and bin(int(r[11])).count('1')>bin(int(r[9])).count('1') and int(r[18])>0
        d[n,k,l][s,t,v]=(correct*25/k,eligible and continuous,strong)
for key,data in sorted(d.items()):
    u=summary[key]
    J,kept,strong=zip(*data.values())
    assert float(u['J'])==statistics.mean(J) and int(u['eligibleKept'])==sum(kept)
    if key[1]==2:assert float(u['strong'])==sum(strong)
    sub=[(s,t,v) for s,t,v in data if s<26064]
    print(key,'J64',round(statistics.mean(data[q][0] for q in sub),4),'A kept',sum(data[q][1] for q in sub),'of',len(sub),'J64 diff vs 512/2',round(statistics.mean(data[q][0]-d[512,2,key[2]][q][0] for q in sub),4))
