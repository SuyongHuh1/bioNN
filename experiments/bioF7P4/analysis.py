import csv,statistics as st,math
from pathlib import Path
from collections import Counter
seeds=range(103000,103064);ll=[3,6,12,24,48]
assert Path('actual.csv').read_bytes()==Path('ref.csv').read_bytes()
x={}
for s in seeds:
    for row in csv.reader(open(f'raw/{s}.csv')):
        n,l,d,e,w,i,j=map(int,row[:7]);a,b=row[7:]
        assert n==s and (s,l,d,e) not in x and len(a)==len(b)==96
        x[s,l,d,e]=(int(i==2 and j==5),int(i==2)+int(j==5),int(a==b),w,i,j,a,b)
        if not e:assert w==0 and x[s,l,d,e]==x[s,3,d,0]
        assert x[s,l,3,e][3]==w
assert len(x)==3200
count=0
for s in seeds:
    for r in csv.reader(open(f'prior/{s}.csv')):
        if r[1]=='W' and r[4]=='base':
            a=x[s,3,int(r[3]),int(r[2])]
            assert (a[4],a[5],a[6],a[7])==(int(r[9]),int(r[11]),r[10],r[12])
            count+=1
assert count==640
print('P1 192, P2',count)
def col(l,d,e=512,k=0):return [x[s,l,d,e][k] for s in seeds]
with open('matrix.csv','w') as f:
    z=csv.writer(f)
    z.writerow(['train','test','epochs','both_n','correct_pct','equal_n','mean_writes'])
    for e in [0,512]:
        for l in ll:
            for d in ll:
                z.writerow([l,d,e,sum(col(l,d,e)),50*st.mean(col(l,d,e,1)),sum(col(l,d,e,2)),st.mean(col(l,d,e,3))])
            print(e,l,[sum(col(l,d,e)) for d in ll],'matched',50*st.mean(col(l,l,e,1)),sum(col(l,l,e,2)),st.mean(col(l,l,e,3)))
for d in ll[1:]:
    v=[a-b for a,b in zip(col(d,d),col(3,d))]
    m=st.mean(v);h=3.5*st.stdev(v)/8
    flag=0 if sum(abs(t) for t in v)<8 else int(m-h>0)-int(m+h<0)
    print('test',d,*[round(100*t,5) for t in [m,m-h,m+h]],flag,Counter(v))
v=col(12,12);z=3.5;k=sum(v);m=st.mean(v);h=z*st.stdev(v)/8
c=(k+z*z/2)/(64+z*z);w=z*math.sqrt(k*(1-m)+z*z/4)/(64+z*z)
print('absolute',k,m,m-h,m+h,c-w,c+w,int(min(m-h,c-w)>.5)-int(max(m+h,c+w)<.5))
print('example failures',[(s,x[s,12,12,512][4:6]) for s in seeds if not x[s,12,12,512][0]][:4])
