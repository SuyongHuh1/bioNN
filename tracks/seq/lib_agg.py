import os
import numpy as np,os
w=os.environ.get('RAW','raw')
SS=[b+k for b in(90000,91000) for k in range(32)]
pc=lambda x:bin(int(x)).count('1')*25
def cons(m,rev):
    m=int(m);return len({(int(rev)^(j//2)^(j%2))^(0 if m>>j&1 else 1) for j in range(4)})==1
def run(types,arms='OBFMT',path=w,seeds=SS):
    per={}
    for i,a in enumerate(arms):
        L=[l.strip().split(',') for s in seeds for l in open(f'{path}/{s}-{i}.csv')]
        A=[l for l in L if l[0]=='A' and l[2] in types];R=[l for l in L if l[0]=='R' and l[2] in types];S=sum(l[0]=='S' and l[2] in types for l in L)
        fa=np.array([pc(r[10]) for r in R]);mb=np.array([pc(r[11]) for r in R]);nl=np.array([r[14]=='-1' for r in R])
        print(a,'starts',len(A),'skip',S,'| A128 %.1f A4096 %.1f perfect %d const %.0f%% act %.3f'%(np.mean([pc(l[6]) for l in A]),np.mean([pc(l[7]) for l in A]),sum(l[7]=='15' for l in A),100*np.mean([cons(l[7],l[3]) for l in A]),np.mean([float(l[11]) for l in A])),
         '| n',len(R),'dmg1 %.1f dmgBundle %.1f'%(100*sum(int(r[7]) for r in R)/max(1,sum(int(r[6]) for r in R)),100*sum(int(r[9]) for r in R)/max(1,sum(int(r[8]) for r in R))),
         '| A@128 %.1f B@128 %.1f finA %.1f finB %.1f both %d keptA %d never&B %d'%(np.mean([pc(r[16]) for r in R]),np.mean([pc(r[17]) for r in R]),fa.mean(),mb.mean(),((fa==100)&(mb==100)).sum(),(fa==100).sum(),(nl&(mb==100)).sum()),
         'change %.0f toLoss med %.1f Bseen %.0f'%(np.mean([float(r[13]) for r in R]),np.median([float(r[15]) if r[15]!='-1' else float(r[13]) for r in R]),np.mean([int(r[18]) for r in R])))
        d={}
        for s in seeds:
            q=[r for r in R if r[1]==str(s)];st=[l for l in A if l[1]==str(s)]
            if not st: continue
            d[s]=[np.mean([int(r[9])/int(r[8]) for r in q if int(r[8])])*100 if any(int(r[8]) for r in q) else np.nan,np.mean([pc(r[10]) for r in q]) if q else np.nan,np.mean([pc(r[11]) for r in q]) if q else np.nan,100*sum(r[10]=='15'==r[11] for r in q)/len(st),100*sum(l[7]=='15' for l in st)/len(st)]
        per[a]=d
    return per
def cmp(per,x,y):
    for k,n in enumerate(['bundle dmg','final A','final B','both/starts','A perfect']):
        v=np.array([per[x][s][k]-per[y][s][k] for s in per[x] if s in per[y]]);v=v[~np.isnan(v)]
        print(x,'-',y,n,'n',len(v),'%.1f +- %.1f'%(v.mean(),3.5*v.std(ddof=1)/len(v)**.5))
if __name__=='__main__':
    print('T0 only');p=run(['0'])
    for x,y in(('F','B'),('M','B'),('T','B'),('T','M')):cmp(p,x,y)
    print('T0+T5');run(['0','5'])
