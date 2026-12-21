"""Compare C2 N and P with F7-M A endpoints on old seeds."""
import csv,subprocess
seen=0
for seed in range(36000,36004):
    prior={(int(a[1]),int(a[2]),a[3]):(int(a[4]),int(a[12])) for a in csv.reader(open('../bioF7M/raw/%d.csv'%seed))}
    rows=iter(csv.reader(subprocess.check_output(['./run',str(seed),str(seed+1)],text=True).splitlines()))
    for tag,s,t,r,a,m in rows:
        assert tag=='S';m=int(m);ed=0
        for _ in range(128):
            row=next(rows)
            if row[0]=='E':m=int(row[2]);ed+=int(row[3])
        if a in ('N','P'):
            assert prior[int(t),int(r),'I' if a=='N' else 'P']==(m,ed)
            seen+=1
assert seen==32
print('F7-M A masks and edit counts matched',seen)
