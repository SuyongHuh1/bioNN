import csv,sys,statistics as st
from collections import defaultdict
stage=int(sys.argv[1])
data=defaultdict(lambda:defaultdict(list))
for row in csv.reader(open(f's{stage}.csv')):
 s,t,h,m,c,d,n,i,a,b,k,e,r,f,w,z=map(int,row[:16])
 u,v=map(float,row[16:])
 assert t==stage and 0<=a<n and 0<=b<n and 0<=k<n and (m or u<1e-7)
 data[h,m,c,d,n][s].append((i,a==i,b==i and k==i,e/6,r,f,w,z,u,v))
assert len(data)=={1:20,2:25,3:70}[stage]
def mean(a):return sum(a)/len(a)
def fmt(values):return ' '.join('%.2f'%x for x in values)
def ci(x):
 u=mean(x);h=1.984*st.stdev(x)/10
 return fmt([u,u-h,u+h])
grid=[.003,.01,.015,.02,.025,.03,.04,.05,.06,.08]
allstats={}
print('hard mode core dim n | routeA routeBC event resetRel end walk warmRel allWalk allWarm sameDist*1k otherDist*1k split03 merge03 split003 merge003')
for key,g in data.items():
 h,m,c,d,n=key
 assert set(g)==set(range(32601+100*t,32701+100*t))
 byseed=[]
 for s,rows in sorted(g.items()):
    assert sorted(r[0] for r in rows)==list(range(n))
    byseed.append([100*mean([r[j] for r in rows]) for j in range(1,8)]+[100*all(r[j] for r in rows) for j in [6,7]]+[1000*mean([r[j] for r in rows]) if j==8 or n>1 else -1 for j in (8,9)]+[100*mean([r[8]>a if j==8 else r[9]<=a for r in rows]) if j==8 or n>1 else -1 for a in [.03,.003] for j in (8,9)])
 v=list(zip(*byseed));allstats[key]=v
 print(*key,'|',fmt(map(mean,v)))
 if stage==1 and c and m in [4,7]:
    flat=sum(g.values(),[])
    for a in grid:
     print('threshold',a,fmt([100*mean([r[8]>a for r in flat]),100*mean([r[9]<=a for r in flat])]))
if stage==2:
 ref=allstats[0,4,1,48,3];chosen=48
 for d in [24,12,8,4]:
    v=allstats[0,4,1,d,3]
    diff=[[x-y for x,y in zip(v[j],ref[j])] for j in [2,6,4,5]]
    print('delta',d,*[ci(x) for x in diff])
    if min(map(mean,diff))>=-2:chosen=d
 print('selected',chosen)
