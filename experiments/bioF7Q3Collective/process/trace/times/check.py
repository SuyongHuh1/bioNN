import csv
from subprocess import check_output
ref=csv.DictReader(check_output(['../trace','16501','10','0']).decode().splitlines())
rows={(r['seed'],r['kind'],r['mask'],r['loss']):r for r in csv.DictReader(open('paths.csv')) if r['mode']=='A'}
n=0
for r in ref:
    if r['mode']!='2':continue
    v=rows[r['seed'],r['kind'],r['weak'] if int(r['loss']) else '0',r['loss']]
    for k,q in [('pair','pair'),('clear','clear'),('clean','normal'),('recovered','tail')]:
        assert v[q]==r[k]
        n+=1
print('matched',n)
