import csv,glob
import numpy as np
C={'00':'매 틱','03':'매 틱+붙듦','10':'바뀔 때','13':'바뀔 때+붙듦'};KN=['진짜','6/8','4/8','무작위 8','무작위 4']
R=[(f.split('/')[1][:2],l.strip().split(',')) for f in sorted(glob.glob('raw/*.csv')) for l in open(f)];H={};S={}
for c,r in R:
    if r[0]=='H': H.setdefault((c,int(r[2]),int(r[3])),[]).append((int(r[1]),[float(x) for x in r[4:]]))
    else: S.setdefault((c,int(r[2])),[]).append((int(r[1]),[float(x) for x in r[3:]]))
H={k:np.array([v for _,v in sorted(a)]) for k,a in H.items()};S={k:np.array([v for _,v in sorted(a)]) for k,a in S.items()}
def ci(d,t,s=1,u=''):
    d=np.array(d)*s;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5
    print('   %s %+.3f [%.3f, %.3f]%s (n%d)'%(t,m,m-e,m+e,u,len(d)))
print('시작 하나마다: 경험별 다음 %, 다다음 % (진짜·부분 단서만), 경험별 나온 횟수, 배운 이어짐, 다른 이어짐, 켜진 감각 세포 수')
for c in C:
    print('==',C[c])
    for s in range(4):
        for k in range(5):
            v=H[c,s,k].mean(0);n=s+1
            print('  경험 %d 뒤 %-6s %s| 나온 %s | %.3f %.3f | %.1f'%(s+1,KN[k],('다음 '+' '.join('%.1f'%x for x in 100*v[:n])+' 다다음 '+' '.join('%.1f'%x for x in 100*v[4:4+n])+' ') if k<3 else '',' '.join('%.3f'%x for x in v[8:8+n]),v[12],v[13],v[14]))
print('다음 하나(P5D의 지표) %');[print('  ',C[c],[[float(round(100*x,1)) for x in S[c,s].mean(0)[:s+1]] for s in range(4)]) for c in ('00','10')]
print('판정 1 관문: 경험 2 뒤 무작위 8에서 배운 이어짐 (기준 0.10)')
for c in ('10','13'): ci(H[c,1,3][:,12],C[c])
print('판정 2 대가: 경험 1 뒤 다다음');ci(H['10',0,0][:,4]-H['00',0,0][:,4],'바뀔 때 - 매 틱',100,'%p')
print('판정 3 붙듦: 경험 1 뒤 다다음');ci(H['13',0,0][:,4]-H['10',0,0][:,4],'바뀔 때+붙듦 - 바뀔 때',100,'%p');ci(H['13',0,0][:,4]-H['00',0,0][:,4],'바뀔 때+붙듦 - 매 틱',100,'%p')
print('보조')
for c in ('00','03'): ci(H[c,1,3][:,12],'무작위 8에서 배운 이어짐: '+C[c])
ci(H['03',0,0][:,4]-H['00',0,0][:,4],'경험 1 뒤 다다음: 매 틱+붙듦 - 매 틱',100,'%p');ci(H['13',0,0][:,4]-H['03',0,0][:,4],'경험 1 뒤 다다음: 바뀔 때+붙듦 - 매 틱+붙듦',100,'%p')
for s in (1,3): ci(H['13',s,0][:,4]-H['03',s,0][:,4],'경험 %d 뒤 경험 1 다다음: 바뀔 때+붙듦 - 매 틱+붙듦'%(s+1),100,'%p');ci(H['13',s,0][:,0]-H['03',s,0][:,0],'경험 %d 뒤 경험 1 다음: 바뀔 때+붙듦 - 매 틱+붙듦'%(s+1),100,'%p')
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('config kind seed stage start_or_v v1 v2 v3 v4 v5 v6 v7 v8 v9 v10 v11 v12 v13 v14 v15'.split());[w.writerow([c]+r+['']*(19-len(r))) for c,r in R]
