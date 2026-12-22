import csv,glob
import numpy as np
RN={'0':'없음','1':'시간','5':'자리 공유','9':'쓰임','13':'자리 공유+쓰임'}
R=[(f.split('/')[1].split('_')[0],l.strip().split(',')) for f in sorted(glob.glob('raw/*.csv')) for l in open(f)];D={}
for c,r in R:
    k=(c,r[0],int(r[2]))+((int(r[3]),) if r[0]=='F' else ());D.setdefault(k,[]).append((int(r[1]),[float(x) for x in r[(4 if r[0]=='F' else 3):]]))
D={k:np.array([v for _,v in sorted(a)]) for k,a in D.items()}
C=sorted({c for c,_ in R},key=lambda c:[int(x) for x in c.split('-')])
S=lambda c,s:D[c,'S',s];old=lambda c:S(c,3)[:,:3].mean(1);new=lambda c:np.mean([S(c,s)[:,s] for s in (1,2,3)],0);tot=lambda c:S(c,3)[:,:4].sum(1);two=lambda c,s,m:D[c,'F',s,m][:,1]
def nm(c): r,t,g,h=c.split('-');return '%s T%s 빈%s%s'%(RN[r],t,g,' 위치섞음' if h=='1' else '')
def ci(t,d,u=100):
    d=np.array(d)*u;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.2f [%.2f, %.2f]%s (n%d)'%(t,m,m-e,m+e,'%p' if u==100 else '',len(d)))
P=lambda a:' '.join('%.1f'%(100*x) for x in a)
print('한 걸음 %: 경험 1 뒤 | 2 뒤 | 3 뒤 | 4 뒤 ; 옛 기억, 새 학습, 담긴 양 ; 다다음(경험 2 뒤 1과 2, 4 뒤 합) ; 단계별 굳은 정도 평균 % ; 경험당 고친 횟수')
for c in C:
    g=[100*D[c,'G',s][:,0].mean() for s in (1,2,3)] if (c,'G',1) in D else [0,0,0]
    print(c,nm(c)+':',' | '.join(P(S(c,s).mean(0)[:s+1]) for s in range(4)),'; %.1f %.1f %.2f'%(100*old(c).mean(),100*new(c).mean(),tot(c).mean()),'; %.1f %.1f %.2f'%(100*two(c,1,0).mean(),100*two(c,1,1).mean(),sum(two(c,3,m).mean() for m in range(4))),';',' '.join('%.1f'%x for x in g),'; %.0f'%np.mean([S(c,s)[:,4].mean() for s in range(4)]))
B='0-512-0-0';print('섞어 배움(없음): 한 걸음',P(S(B,4).mean(0)[:4]),'담긴 양 %.2f'%S(B,4)[:,:4].sum(1).mean())
X,X0,XS='13-512-2048-0','13-512-0-0','13-512-2048-1'
print('판정');ci('1 옛 기억: 빈 시간 있음-없음',old(X)-old(X0));ci('2a 옛 기억: 주 규칙-굳지 않음',old(X)-old(B));ci('2b 새 학습: 주 규칙-굳지 않음',new(X)-new(B));ci('3 옛 기억: 주 규칙-위치 섞음',old(X)-old(XS));ci('4a 옛 기억, 빈 시간 없음: 쓰임-주 규칙',old('9-512-0-0')-old(X0));ci('4b 옛 기억, 빈 시간 있음: 쓰임-주 규칙',old('9-512-2048-0')-old(X));ci('5 담긴 양: 주 규칙-거의 즉시',tot(X)-tot('1-64-0-0'),1)
print('보조');ci('담긴 양: 주 규칙-굳지 않음',tot(X)-tot(B),1);ci('담긴 양: 섞어 배움-주 규칙',S(B,4)[:,:4].sum(1)-tot(X),1);ci('담긴 양: 위치 섞음-굳지 않음',tot(XS)-tot(B),1)
for r in ('1','5','9','13'): ci('옛 기억, 빈 시간 있음-없음: '+RN[r],old(r+'-512-2048-0')-old(r+'-512-0-0'));ci('새 학습, 빈 시간 있을 때: %s-굳지 않음'%RN[r],new(r+'-512-2048-0')-new(B))
ci('옛 기억, 빈 시간 없음: 시간-자리 공유',old('1-512-0-0')-old('5-512-0-0'));ci('옛 기억: 거의 즉시-굳지 않음',old('1-64-0-0')-old(B));ci('새 학습: 거의 즉시-굳지 않음',new('1-64-0-0')-new(B))
for t in ('128','2048'): ci('T%s 옛 기억, 빈 시간 있음-없음'%t,old('13-%s-2048-0'%t)-old('13-%s-0-0'%t));ci('T%s 담긴 양: 빈 시간 있음-굳지 않음'%t,tot('13-%s-2048-0'%t)-tot(B),1)
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('config kind seed stage v1 v2 v3 v4 v5 v6 v7'.split());[w.writerow([c]+r+['']*(10-len(r))) for c,r in R]
