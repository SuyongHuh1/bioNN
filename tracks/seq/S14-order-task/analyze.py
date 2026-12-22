import numpy as np,os
w=os.environ.get('RAW','raw');pc=lambda x:bin(int(x)).count('1')*25
def ci(d): d=np.array(d,float);d=d[~np.isnan(d)];return '%.1f +- %.1f (n%d)'%(d.mean(),3.5*d.std(ddof=1)/len(d)**.5,len(d))
P={}
for l in (0,.5,.8):
    fs=[f'{w}/{l}_{q}.csv' for q in range(98000,98064)];L=[x.strip().split(',') for f in fs if os.path.exists(f) for x in open(f)]
    A={(x[1],x[2]):x for x in L if x[0]=='A'};R={(x[1],x[2],x[3]):x for x in L if x[0]=='R' and x[4]!='15'};M={(x[1],x[2],x[3]):x for x in L if x[0]=='M'};P[l]=(A,R,M)
    print('leak',l,'files',sum(map(os.path.exists,fs)),'starts',len(A),'A init %.1f @128 %.1f final %.1f perfect %d'%(*[np.mean([pc(x[i]) for x in A.values()]) for i in (3,4,5)],sum(x[5]=='15' for x in A.values())),'epochs med',np.median([int(x[6]) for x in A.values()]),'act %.3f'%np.mean([float(x[8]) for x in A.values()]))
    for m,nm in (('1','B other order'),('2','B new stimuli')):
        x=[v for k,v in R.items() if k[2]==m];fa=np.array([pc(v[5]) for v in x]);mb=np.array([pc(v[6]) for v in x])
        print('   SEQ',nm,'n',len(x),'A %.1f B %.1f both %d A100 %d epB %.0f W %.0f'%(fa.mean(),mb.mean(),((fa==100)&(mb==100)).sum(),(fa==100).sum(),np.mean([int(v[7]) for v in x]),np.mean([int(v[8]) for v in x])))
        x=[v for k,v in M.items() if k[2]==m];print('   MIX',nm,'n',len(x),'A %.1f B %.1f both %d'%(np.mean([pc(v[4]) for v in x]),np.mean([pc(v[5]) for v in x]),sum(v[4]==v[5]=='15' for v in x)))
S=[str(q) for q in range(98000,98064)]
def sm(D,fn,keys): return {s:np.mean([fn(D[k]) for k in keys if k[0]==s]) if any(k[0]==s for k in keys) else np.nan for s in S}
for l in (.5,.8):
    A,R,M=P[l];A0,R0,M0=P[0]
    k=[x for x in A if x in A0];a,b=sm(A,lambda x:100*(x[5]=='15'),k),sm(A0,lambda x:100*(x[5]=='15'),k);print('leak',l,'- 0 | A perfect%',ci([a[s]-b[s] for s in S]))
    for m in '12':
        k=[x for x in R if x in R0 and x[2]==m]
        for nm,fn in (('A',lambda x:pc(x[5])),('B',lambda x:pc(x[6]))):
            a,b=sm(R,fn,k),sm(R0,fn,k);print('     seq B',m,nm,ci([a[s]-b[s] for s in S]))
        both=lambda P_,s:50*sum((s,r,m) in P_ and P_[(s,r,m)][5]==P_[(s,r,m)][6]=='15' for r in '01');print('     seq B',m,'both% starts',ci([both(R,s)-both(R0,s) for s in S if (s,'0') in A and (s,'0') in A0]))
        k=[x for x in M if x in M0 and x[2]==m];fn=lambda x:100*(x[4]==x[5]=='15');a,b=sm(M,fn,k),sm(M0,fn,k);print('     mix B',m,'both%',ci([a[s]-b[s] for s in S]))
for l in P:
    R=P[l][1];d=[np.mean([pc(R[(s,r,'1')][5])-pc(R[(s,r,'2')][5]) for r in '01' if (s,r,'1') in R and (s,r,'2') in R] or [np.nan]) for s in S];print('leak',l,'A: other order - new stimuli',ci(d))
