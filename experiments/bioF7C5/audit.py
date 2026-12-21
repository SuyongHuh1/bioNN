import csv, gzip, subprocess
def records(lines,old):
    for row in csv.reader(lines):
        if row[0]=='S':
            if int(row[1])>=62002:break
            arm=row[4]
        if arm not in 'NX':continue
        if old and row[0]=='E':
            k,j,p,q,tr,toss,u,v,n,*ids=row
            assert u=='0'
            row=['E',j,p,v]+[str(int(i)//4) for i in ids[:int(n)]] if int(n) else ['Z',j]
        elif row[0]=='E':del row[4]
        yield row
old=list(records(gzip.open('../bioF7C4/seeds-62000-62015.csv.gz','rt'),True))
new=list(records(subprocess.check_output(['./run','62000','62002'],text=True).splitlines(),False))
assert len(old)==2064 and old==new
print('C4 N/X replay, common records matched',len(old))
