import csv,glob
import numpy as np
C={'0000':'매 틱','1000':'바뀔 때','1300':'바뀔 때+바깥 붙듦','1010':'바뀔 때+버팀','1001':'바뀔 때+길이','1011':'바뀔 때+버팀+길이','0011':'매 틱+버팀+길이'}
R=[(f.split('/')[1][:4],l.strip().split(',')) for f in sorted(glob.glob('raw/*.csv')) for l in open(f)];F={};S={}
for c,r in R:
    if r[0]=='F': F.setdefault((c,int(r[2]),int(r[3])),[]).append((int(r[1]),[float(x) for x in r[4:]]))
    else: S.setdefault((c,int(r[2])),[]).append((int(r[1]),[float(x) for x in r[3:]]))
F={k:np.array([v for _,v in sorted(a)]) for k,a in F.items()};S={k:np.array([v for _,v in sorted(a)]) for k,a in S.items()}
def ci(t,d):
    d=np.array(d)*100;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5
    print('   %s %+.2f [%.2f, %.2f]%% (n%d)'%(t,m,m-e,m+e,len(d)))
P=lambda a:' '.join('%.1f'%(100*x) for x in a)
for c in C:
    print('==',c,C[c])
    for s in range(5):
        n=min(s+1,4);print('  %s 한 걸음 %s | 다음 %s | 다다음 %s'%('경험 %d 뒤'%(s+1) if s<4 else '섞어 배움',P(S[c,s].mean(0)[:n]),P([F[c,s,m][:,0].mean() for m in range(n)]),P([F[c,s,m][:,1].mean() for m in range(n)])))
    f=F[c,0,0];ok=f[:,0]>0;print('  경험 1 뒤 맞힌 다음 자극의 지속 틱 %.2f, 켜진 감각 세포 %.1f, 덧붙은 자극이 있는 비율 %.1f%%'%(f[ok,3].mean(),f[:,4].mean(),100*f[:,2].mean()))
q=lambda c,s,m,i=1:F[c,s,m][:,i];tot=lambda c,s:sum(q(c,s,m) for m in range(4))
print('판정');ci('1 스스로 이어 감: 1011-1000',q('1011',0,0)-q('1000',0,0));ci('2 길이 변화: 1001-1000',q('1001',0,0)-q('1000',0,0));ci('3 버팀: 1011-1001',q('1011',0,0)-q('1001',0,0));ci('4 바깥 붙듦과: 1011-1300',q('1011',0,0)-q('1300',0,0));ci('5 경험 2 뒤 경험 1 다다음: 1011',q('1011',1,0));ci('6 섞어-차례 합: 1011',tot('1011',4)-tot('1011',3))
print('보조');ci('경험 1 다다음: 1010-1000',q('1010',0,0)-q('1000',0,0));ci('경험 1 다다음: 1011-0000',q('1011',0,0)-q('0000',0,0))
for i,t in ((0,'다음'),(1,'다다음')): ci('경험 2 뒤 경험 1 %s: 1011-0011'%t,q('1011',1,0,i)-q('0011',1,0,i));ci('경험 2 뒤 경험 1 %s: 1011-1000'%t,q('1011',1,0,i)-q('1000',1,0,i))
for c in C: ci('네 경험 다다음의 합: 섞어 %s'%c,tot(c,4));ci('네 경험 다다음의 합: 차례 %s'%c,tot(c,3))
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('config kind seed stage exp_or_v v1 v2 v3 v4 v5 v6'.split());[w.writerow([c]+r+['']*(10-len(r))) for c,r in R]
