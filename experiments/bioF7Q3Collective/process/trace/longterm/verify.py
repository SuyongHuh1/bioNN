import csv,subprocess
from pathlib import Path
def read(cmd):
    with open('../forget/cuts.txt') as f:return list(csv.DictReader(subprocess.check_output(cmd,text=True,stdin=f).splitlines()))
for n in ('paths','mix'):
    old=read(['../continual/extra','20501','20510',n,'O'])
    new=read(['./main','20501','20510',n,'O'])
    assert len(old)==len(new)>0
    for a,b in zip(old,new):
        assert all(a[k]==b[k] for k in b if k!='locked')
    print(n,len(old),'matched')
with open('fpaths.csv') as f:
    ref=[x for x in csv.DictReader(f) if x['mode']=='O' and int(x['seed'])<=21010]
assert ref==read(['./main','21001','21010','paths','O'])
print('follow O matched')
