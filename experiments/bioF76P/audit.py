import csv,subprocess
d={tuple(int(a[k]) for k in ('seed','type','rev')):[int(a[k]) for k in ('init','A','AB','Bonly','Bscore','Bctrl')] for a in csv.DictReader(open('../bioE0/main0.csv'))}
n=0
for s in sorted(set(k[0] for k in d)):
    for l in subprocess.check_output(['./run',str(s),str(s+1)],text=True).splitlines():
        if l.startswith('S,'):
            a=list(map(int,l.split(',')[1:]))
            assert a[3:9]==d[tuple(a[:3])]
            n+=1
assert n==len(d)
print('E0 main0.csv matched conditions',n,'masks',6*n)
