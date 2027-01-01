from collections import defaultdict
import csv, statistics as st
exec(open("stats.py").read().split("d=read(")[0])
for f,n in [('switch',21),('exclude',18)]:
 d=read(f)
 print(f,'N before after restore frozen | paths adaptive frozen | changes reversal | deltaN deltaP')
 for p,g in d.items():
    assert set(g)==set(range(30851,31001))
    rows=[]
    for a in g.values():
        assert len(a)==66 and a[60-6]==a[10]
        if p[0] in 'AB': assert a[18:39]==a[45:66] and a[33:39]==a[39:45]
        vals=[bits(a[j])*100/24 for j in (15,36,42,63)]+[bits(a[j])*100/n for j in (32,59)]+[a[28]-a[11],bits(a[10]^a[27])]
        rows.append(vals+[vals[1]-vals[3],vals[4]-vals[5]])
    print(p,*[(ci(x) if j>=8 else mean(x)) for j,x in enumerate(zip(*rows))])
