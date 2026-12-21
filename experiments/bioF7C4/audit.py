"""Cross-version replay, separate from the primary sample."""
import csv,gzip,subprocess
for start,path,arms in [(59000,'bioF7C1/supplement','X'),(61000,'bioF7C3','NO')]:
    def rows(data):
        for row in csv.reader(data):
            if row[0]=='S':
                if int(row[1])>=start+2:break
                arm=row[4]
            if arm in arms:yield row
    old=list(rows(gzip.open(f'../{path}/seeds-{start}-{start+15}.csv.gz','rt')))
    new=list(rows(subprocess.check_output(['./run',str(start),str(start+2)],text=True).splitlines()))
    assert len(old)==len(new)==129*8*len(arms)
    for x,y in zip(old,new):
        if y[0]=='S':m=int(y[-1])
        if y[0]!='E':assert x==y;continue
        k,j,p,q,tr,toss,u,v,n,*ids=y
        if arms=='X':
            assert x[:2]==[k,j] and x[4:]==[n,p,str(m) if int(v) else p]+[str(int(i)//4) for i in ids[:int(n)]]
            m=int(x[6])
        else:
            assert v=='0' and x==[k,j,p,q,tr,x[5] if x[5]=='-1' else toss,u,n]+ids
    print(path,arms,len(old),'records matched')
