import csv,glob
import numpy as np
N=['0 매 틱','1 내가 바뀔 때','2 둘레가 바뀔 때','3 아무 때(1의 대조)','4 아무 때(2의 대조)']
R=[l.strip().split(',') for f in sorted(glob.glob('raw/*.csv')) for l in open(f)];D={}
for r in R: D.setdefault(tuple(map(int,r[2:6])),[]).append((int(r[1]),[float(x) for x in r[6:]]))
D={k:np.array([v for _,v in sorted(a)]) for k,a in D.items()}
def h(F,g,Ls,c=0,ep=2048): return np.mean([D[F,g,ep,L][:,c] for L in Ls],0)
def ci(d,t):
    d=np.array(d)*100;u=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5
    print('   %s %+.2f [%.2f, %.2f]%%p (n%d, 0 아닌 시드 %d)'%(t,u,u-e,u+e,len(d),(d!=0).sum()))
SH=[3,4,5,6];HE=[5,8,11];LO=[9,10,11,12];XX=[16,20];TE=[3,4,5,6,7,8,9,10,11,12,16,20]
for ep in (512,2048):
  for F in (0,1):
    print('==',ep,'에포크, 감각 피로','있음' if F else '없음','| 둘 다 전환 맞음 반복 (전환 중 맞음)')
    for g in range(5):
        s='  %-14s'%N[g]
        for n,Ls in (('3~6',SH),('겪지 않은 5·8·11',HE),('9~12',LO),('16·20',XX)):
            v=[100*h(F,g,Ls,c,ep).mean() for c in range(4)];s+=' | %s %.1f %.1f %.1f %.1f (%.0f%%)'%((n,)+tuple(v)+(100*v[2]/v[1] if v[1] else 0,))
        print(s,'| 수정 %.0f'%D[F,g,ep,3][:,4].mean())
print('길이별 둘 다 %',TE)
for F in (0,1):
    for g in range(5): print('  ','피로' if F else '    ',N[g],[float(round(100*D[F,g,2048,L][:,0].mean(),1)) for L in TE])
print('판정 1 짧아도');ci(h(0,2,SH)-h(0,0,SH),'둘레 - 매 틱');ci(h(0,2,SH)-h(0,4,SH),'둘레 - 아무 때')
print('판정 2 겪지 않은 길이');ci(h(0,2,HE)-h(0,0,HE),'둘레 - 매 틱');ci(h(0,2,HE)-h(0,4,HE),'둘레 - 아무 때')
print('판정 3 길이 무관');ci(h(0,2,SH,1)-h(0,2,LO,1),'둘레 전환율 3~6 - 9~12')
print('판정 4 내가 바뀔 때');ci(h(0,1,SH)-h(0,0,SH),'내가 - 매 틱');ci(h(0,1,SH)-h(0,3,SH),'내가 - 아무 때')
print('보조');ci(h(1,2,SH)-h(0,2,SH),'둘레: 피로 있음 - 없음, 3~6');ci(h(1,2,HE)-h(0,2,HE),'둘레: 피로 있음 - 없음, 5·8·11');ci(h(0,2,SH)-h(0,2,LO),'둘레 둘 다 3~6 - 9~12');ci(h(0,2,HE)-h(1,0,HE),'둘레(피로 없음) - 매 틱+피로, 5·8·11')
for n,Ls in (('3~6',SH),('5·8·11',HE),('9~12',LO),('16·20',XX)): ci(2*h(0,2,Ls,2)-h(0,2,Ls,1),'둘레 갈래 '+n)
ci(h(0,2,HE)-h(0,2,HE,0,512),'둘레 5·8·11: 2048 - 512에포크')
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('seed fatigue gate epoch test_L both switched correct repeated writes'.split());[w.writerow(r[1:]) for r in R]
