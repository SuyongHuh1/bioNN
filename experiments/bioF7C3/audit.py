"""Replay first four published C2 seeds and check N raw states and proposals."""
import csv,subprocess,gzip
prior=[]
for row in csv.reader(gzip.open('../bioF7C2/seeds-60000-60015.csv.gz','rt')):
    if row[0]=='S':
        if int(row[1])>=60004:break
        arm=row[4]
    if arm=='N':prior.append(row)
i=0
for row in csv.reader(subprocess.check_output(['./run','60000','60004'],text=True).splitlines()):
    if row[0]=='S':arm=row[4]
    if arm!='N':continue
    old=prior[i];i+=1
    if row[0]=='E':
        k,j,o,a,tr,toss,u,n,*ids=row
        assert u=='0' and old==[k,j,o,n,tr,a,n]+ids
    else:assert old==row
assert len(prior)==i==16*129
print('C2 base and candidate records replayed',i,'conditions',i//129)
