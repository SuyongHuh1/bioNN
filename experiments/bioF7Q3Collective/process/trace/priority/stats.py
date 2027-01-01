import csv,statistics as st
from collections import defaultdict
data=defaultdict(dict)
den={'N':[24,72,24,8,8],'P':[36,6,6,6,90,15,15,15,7,7,7,7],'C':[42,42,21]*3}
for s,m,a,k,l,n,*v in csv.reader(open('raw.csv')):
 s,m,a,l,n=map(int,[s,m,a,l,n]);v=list(map(int,v))
 assert len(v)==len(den[k]) and all(0<=x<=y for x,y in zip(v,den[k]))
 d=data[k,m,a,l]
 assert s not in d
 d[s]=[100*x/y for x,y in zip(v,den[k])]+[n]
assert len(data)==94
for d in data.values():assert set(d)==set(range(28001,28501))
def col(k,m,a,l,j):return [data[k,m,a,l][i][j] for i in range(28001,28501)]
def sub(x,y):return [a-b for a,b in zip(x,y)]
def ci(x):return '%.2f±%.2f'%(st.mean(x),1.96*st.stdev(x)/len(x)**.5)
for k in 'NP':
 print(k,'m loss arm',('important ordinary novel final all' if k=='N' else 'imp[e r f all] ord[e r f all] first7@7 @21 @42 last7@42'),'live')
 for m in [0,-2,48]:
    for l in [0,25,50,75,90]:
        for a in range(3):
            print(k,m,l,a,*['%.2f'%st.mean(x) for x in zip(*data[k,m,a,l].values())])
        j,h=(0,1) if k=='N' else (3,7)
        def diff(t,b=0):return sub(col(k,m,1,l,t),col(k,m,b,l,t))
        print('delta',k,m,l,ci(diff(j)),ci(diff(h)),ci(sub(diff(j),diff(h))),ci(diff(j,2)),ci(diff(-1)))
print('cue m reset/AD/DA [prefix full pair] delta AD-reset DA-reset AD-DA')
for m in [0,-12,-24,-36]:
 c=lambda j:col('C',m,0,0,j)
 print('cue',m,*['%.2f'%st.mean(c(i)) for i in range(9)],*[ci(sub(c(i),c(j))) for i,j in [(5,2),(8,2),(5,8)]])
print('36 vs 24 by cue',*[ci(sub(col('C',-36,0,0,i),col('C',-24,0,0,i))) for i in (2,5,8)])
