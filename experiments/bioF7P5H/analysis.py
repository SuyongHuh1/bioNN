import csv,glob
import numpy as np
A=[(f.split('/')[1].rsplit('_',1)[0],l.strip().split(',')) for f in sorted(glob.glob('raw/*.csv')) for l in open(f)];S={};R={}
for c,r in A:
    if r[0]=='S': S.setdefault((c,int(r[2]),int(r[3])),[]).append((int(r[1]),[float(x) for x in r[4:]]))
    else: R.setdefault((c,int(r[2])),[]).append((int(r[1]),[float(x) for x in r[3:]]))
S={k:np.array([v for _,v in sorted(a)]) for k,a in S.items()};R={k:np.array([v for _,v in sorted(a)]) for k,a in R.items()}
def ci(t,d,u=100):
    d=np.array(d)*u;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.2f [%.2f, %.2f]%s (n%d)'%(t,m,m-e,m+e,'%p' if u==100 else '',len(d)))
acc=lambda c,s:R[c,s][:,2]/np.maximum(1,R[c,s][:,3])
print('되켜짐: 최근 자극이 나온 틱 %, 옛 경험 %, 이어짐 정확도 % (이어짐이 없으면 0), 자극 종류/6, 이어짐 종류/4, 원래와 완전히 같은 비율 %, 조용한 틱 %')
for c in ('g','g-once','g-nolink','g-nofatigue','g-noexcite','g-M64','g-M256'):
    for s in range(4):
        x=R[c,s];print('  %-12s 경험 %d 뒤 %.1f %.1f %.1f %.2f %.2f %.1f %.1f'%(c,s+1,100*x[:,0].mean(),100*x[:,1].mean(),100*acc(c,s).mean(),x[:,5].mean(),x[:,6].mean(),100*x[:,7].mean(),100*x[:,8].mean()))
T=('t-replay','t-shuffle','t-real','t-half','t-correct','t-timed','t-both')
print('옮김: 경험 1의 한 걸음 %, 앞 → 뒤');a=lambda c,j=1:S[c,0,j][:,0]
for c in T: print('  %-10s %.1f → %.1f'%(c,100*a(c,0).mean(),100*a(c).mean()))
print('판정');ci('1a 최근 자극이 나온 틱의 비율',R['g',0][:,0]);ci('1b 이어짐의 정확도',acc('g',0));ci('2 정확도: 연결 있음-없음',acc('g',0)-acc('g-nolink',0));ci('3 경험 4 뒤 최근-옛',R['g',3][:,0]-R['g',3][:,1])
ci('4a 되켜짐 뒤-앞',a('t-replay')-a('t-replay',0));ci('4b 되켜짐-순서 섞음',a('t-replay')-a('t-shuffle'));ci('5 되켜짐-실제',a('t-replay')-a('t-real'));ci('6 맞는 이어짐: 3틱 맞춤-그대로',a('t-both')-a('t-correct'))
print('보조');ci('맞는 이어짐+3틱-실제',a('t-both')-a('t-real'));ci('3틱 맞춤만-절반 기준 그대로',a('t-timed')-a('t-half'));ci('맞는 이어짐만-절반 기준 그대로',a('t-correct')-a('t-half'));ci('순서 섞음 뒤-앞',a('t-shuffle')-a('t-shuffle',0))
for c in ('g-once','g-nofatigue','g-noexcite','g-M64','g-M256'): ci('이어짐 정확도: %s-기준'%c,acc(c,0)-acc('g',0));ci('이어짐 종류: %s-기준'%c,R[c,0][:,6]-R['g',0][:,6],1)
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('config kind seed stage v1 v2 v3 v4 v5 v6 v7 v8 v9'.split());[w.writerow([c]+r+['']*(12-len(r))) for c,r in A]
