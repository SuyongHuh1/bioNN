"""Cross-check Q against published P trajectories, including inverted histories."""
import subprocess,gzip,csv
from collections import defaultdict
p={};scores={};tr={}
for line in csv.reader(gzip.open('../bioF76P/seeds-56000-56015.csv.gz','rt')):
    tag,*v=line;a=list(map(int,v))
    if tag=='S':
        s,t,r,*values=a;k=s,t,r;p[k]=values
    if tag=='Z':scores[k,a[0]]=a[1:]
    if tag=='T':tr[k,*a[:3]]=a[3:]
n=0;m=0;cases=set()
for line in subprocess.check_output(['./run','56000','56016'],text=True).splitlines():
    tag,*v=line.split(',');a=list(map(int,v))
    if tag=='S':
        s,t,r,I,A,C,ma,mc,eligible=a;k=s,t,r;opp=s,t,1-r;cases.add(k)
        assert I==p[k][0] and A==p[k][1] and C==p[opp][1]
        assert eligible==(15&~(I|p[k][2]|p[k][3]))
    if tag=='Z':
        arm,u,b,*rest=a
        old=scores[opp if arm==1 else k,int(arm==2)]
        assert [u^(15 if arm==1 else 0),b,*rest[-4:]]==old
        n+=1
    if tag=='T':
        arm,i,rep,*vals=a
        if arm!=1 and A&(1<<i):
            assert vals==tr[k,int(arm==2),i,rep]
            m+=1
assert set(p)==cases and n==192 and m>0
print('6P overlap: conditions',len(cases),'starting states',n,'R and F repeat outcomes',m)
