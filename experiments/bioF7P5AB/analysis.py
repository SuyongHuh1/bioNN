import csv,glob
import numpy as np
R=[l.strip().split(',') for f in sorted(glob.glob('raw/*.csv')) for l in open(f)]
N=['0 없음','1 끝 신호','2 아무 때 신호','3 변화 감지','4 감각 피로','5 신호+피로','6 엉뚱한 피로']
D={}
for r in R: D.setdefault((int(r[3]),int(r[4]),int(r[5])),[]).append((int(r[1]),[float(x) for x in r[6:]]))
D={k:np.array([v for _,v in sorted(a)]) for k,a in D.items()}
def ci(d,t): d=np.array(d)*100;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.2f [%.2f, %.2f]%%p (n%d, 0 아닌 시드 %d)'%(t,m,m-e,m+e,len(d),(d!=0).sum()))
print('같은 길이로 배우고 검사: 둘 다 / 전환 / 맞음 / 반복 / 갈래(맞음-틀림), 수정 수')
for L in (3,6,12,24):
    print('가운데',L,'틱')
    for a in range(7): v=D[a,L,L];print('  %-10s %.1f%% %.1f%% %.1f%% %.1f%% %+.1f%% | %.0f'%((N[a],)+tuple(100*v[:,:4].mean(0))+(100*(2*v[:,2]-v[:,1]).mean(),v[:,4].mean())))
for L in (6,12,24):
    print('===== %d틱'%L,'' if L<24 else '(보조)');d=lambda a:D[a,L,L]
    print(' 판정1 갈래');[ci(2*d(a)[:,2]-d(a)[:,1],N[a]) for a in (0,1,3,4,5)]
    print(' 판정2');ci(d(1)[:,0]-d(0)[:,0],'끝 신호 - 없음: 둘 다');ci(d(1)[:,0]-d(2)[:,0],'끝 신호 - 아무 때: 둘 다');ci(d(1)[:,1]-d(0)[:,1],'끝 신호 - 없음: 전환')
    print(' 판정3');ci(d(4)[:,0]-d(0)[:,0],'감각 피로 - 없음: 둘 다');ci(d(4)[:,0]-d(6)[:,0],'감각 피로 - 엉뚱한 피로: 둘 다');ci(d(4)[:,1]-d(0)[:,1],'감각 피로 - 없음: 전환')
    print(' 보조');ci(d(3)[:,0]-d(0)[:,0],'변화 감지 - 없음: 둘 다');ci(d(5)[:,0]-d(4)[:,0],'신호+피로 - 피로: 둘 다');ci(d(4)[:,0]-d(1)[:,0],'피로 - 끝 신호: 둘 다')
print('배운 길이(줄) × 검사 길이(칸) 둘 다 %')
for a in range(7):
    print(N[a]);[print('  ',L,[float(round(100*D[a,L,M][:,0].mean(),1)) for M in (3,6,12,24)]) for L in (3,6,12,24)]
print('전환한 답 중 맞은 수 / 전환한 답 수 (방식 2는 여덟 번 평균이라 제외)')
for L in (3,6,12,24): print('  ',L,'틱',{N[a]:'%d/%d'%(round(2*D[a,L,L][:,2].sum()),round(2*D[a,L,L][:,1].sum())) for a in (0,1,3,4,5,6)})
print('사전에 정하지 않은 비교')
for L in (6,12,24): ci(D[5,L,L][:,0]-D[0,L,L][:,0],'%d틱 신호+피로 - 없음: 둘 다'%L)
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('seed method train_L test_L both switched correct repeated writes'.split())
    for r in R: w.writerow([r[1],r[3],r[4],r[5]]+r[6:])
