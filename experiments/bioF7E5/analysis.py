import csv
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list))
for r in csv.DictReader(open('cases.csv')):
    if r['limit']=='256':
        for c in 'ab':V[r['world'],r['arm'],c][r['seed']].append(100*float(r[c]))
def ci(x):n=len(x);m=sum(x)/n;return f'{m:6.1f} ±{4.5*(sum((q-m)**2 for q in x)/(n-1)/n)**.5:.1f}'
g=lambda *k:[sum(v)/len(v) for _,v in sorted(V[k].items())]
for w in('xor','both'):
    for a in('none','fired','fired_threshold','n3'):print(f'{w:5s}{a:16s} 겪음',ci(g(w,a,'a')),' 처음',ci(g(w,a,'b')))
    for a,b in(('fired','none'),('fired_threshold','none'),('fired','n3'),('fired_threshold','n3')):print(f'      처음 {a} - {b}:',ci([x-y for x,y in zip(g(w,a,'b'),g(w,b,'b'))]))
