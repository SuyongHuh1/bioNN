import csv,glob
import numpy as np
A=[(f.split('/')[1].rsplit('_',1)[0],l.strip().split(',')) for f in sorted(glob.glob('raw/*.csv')) for l in open(f)];S={};R={}
for c,r in A:
    if r[0]=='S': S.setdefault((c,int(r[3])),[]).append((int(r[1]),float(r[4])))
    else: R.setdefault(c,[]).append((int(r[1]),[float(x) for x in r[3:]]))
S={k:np.array([v for _,v in sorted(a)]) for k,a in S.items()};R={k:np.array([v for _,v in sorted(a)]) for k,a in R.items()}
def ci(t,d):
    d=np.array(d)*100;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.2f [%.2f, %.2f]%%p (n%d)'%(t,m,m-e,m+e,len(d)))
C=('value','time','valuetime','race','hold','hold-shuffle','real','race-real','diag-short','diag-long','diag-order','diag-order-short','value-4x','hold-4x')
print('한 걸음 %: 앞 → 뒤 | 무리: 최근 자극이 나온 틱 %, 이어짐 정확도 %, 이어짐 종류/4, 머묾 평균 틱, 1틱만 머문 비율 %')
for c in C: x=R[c];print('  %-17s %.1f → %.1f | %.1f %.1f %.2f %.2f %.1f'%(c,100*S[c,0].mean(),100*S[c,1].mean(),100*x[:,0].mean(),100*(x[:,2]/np.maximum(1,x[:,3])).mean(),x[:,6].mean(),x[:,9].mean(),100*x[:,10].mean()))
a=lambda c:S[c,1]
print('판정');ci('1a 시간 문턱-값 문턱',a('time')-a('value'));ci('1b 값x시간-값 문턱',a('valuetime')-a('value'));ci('2 경주-값 문턱, 실제 경험',a('race-real')-a('real'));ci('3 경주-값 문턱, 되켜짐',a('race')-a('value'))
ci('4a 버팀-값 문턱',a('hold')-a('value'));ci('4b 버팀-순서 섞음',a('hold')-a('hold-shuffle'));ci('5 네 배 되켜짐: 버팀-값 문턱',a('hold-4x')-a('value-4x'));ci('6a 진단: 짧은 것만 늘림-그대로',a('diag-short')-a('value'));ci('6b 진단: 긴 것만 자름-그대로',a('diag-long')-a('value'))
print('보조');ci('버팀, 네 배-한 배',a('hold-4x')-a('hold'));ci('값 문턱, 네 배-한 배',a('value-4x')-a('value'));ci('네 배 버팀-실제',a('hold-4x')-a('real'));ci('실제 순서: 짧은 것 늘림-되켜짐 길이',a('diag-order-short')-a('diag-order'));ci('실제 순서, 되켜짐 길이-실제',a('diag-order')-a('real'));ci('값 문턱 뒤-앞',a('value')-S['value',0]);ci('버팀 뒤-앞',a('hold')-S['hold',0])
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('config kind seed stage v1 v2 v3 v4 v5 v6 v7 v8 v9 v10 v11 v12'.split());[w.writerow([c]+r+['']*(15-len(r))) for c,r in A]
