import csv,glob
import numpy as np
N=['0 없음','1 끝 신호','2 아무 때 신호','3 변화 감지','4 감각 피로','5 신호+피로','6 엉뚱한 피로','7 변화+피로']
Q='both switched correct repeated writes'.split()
def load(d,tag): return [l.strip().split(',') for f in sorted(glob.glob(d+'/*.csv')) for l in open(f) if l.startswith(tag)]
V=load('raw','V');T=load('recheck','T');D={}
for r in V: D.setdefault((int(r[2]),int(r[3]),int(r[4]),int(r[5])),[]).append((int(r[1]),[float(x) for x in r[6:]]))
D={k:np.array([v for _,v in sorted(a)]) for k,a in D.items()}
def m(fix,a,ep,Ls): return np.mean([D[fix,a,ep,L] for L in Ls],0)
def ci(d,t):
    d=np.array(d)*100;u=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5
    print('   %s %+.2f [%.2f, %.2f]%%p (n%d, 0 아닌 시드 %d)'%(t,u,u-e,u+e,len(d),(d!=0).sum()))
SEEN=[3,4,6,7,9,10,12];HELD=[5,8,11];LONG=[16,20];FAR=[3,4,11,12]
print('1부 · 둘 다 / 전환 / 맞음 / 반복 (%), 전환 중 맞음')
for fix,fn in ((0,'매번 다른 길이'),(1,'늘 7틱')):
  for ep in (512,2048):
    print('==',fn,ep,'에포크')
    for a in range(8):
        if (fix,a,ep,3) not in D: continue
        s='  %-10s'%N[a]
        for g,Ls in (('겪은 일곱',SEEN),('겪지 않은 5·8·11',HELD),('더 긴 16·20',LONG)):
            v=m(fix,a,ep,Ls).mean(0);s+=' | %s %.1f %.1f %.1f %.1f (%.0f%%)'%((g,)+tuple(100*v[:4])+(100*v[2]/v[1] if v[1]>0 else 0,))
        print(s,'| 수정 %.0f'%D[fix,a,ep,3][:,4].mean())
print('길이별 둘 다 % (2048에포크)',[3,4,5,6,7,8,9,10,11,12,16,20])
for fix,fn in ((0,'다름'),(1,'7틱')):
    for a in range(8):
        if (fix,a,2048,3) in D: print('  ',fn,N[a],[float(round(100*D[fix,a,2048,L][:,0].mean(),1)) for L in (3,4,5,6,7,8,9,10,11,12,16,20)])
h=lambda a,Ls=HELD,fix=0,ep=2048,c=0:m(fix,a,ep,Ls)[:,c]
print('판정 1 스스로 넘어간다');ci(h(4)-h(0),'감각 피로 - 없음');ci(h(4)-h(6),'감각 피로 - 엉뚱한 피로')
print('판정 2 바깥 끝 신호');ci(h(1)-h(0),'끝 신호 - 없음');ci(h(1)-h(2),'끝 신호 - 아무 때')
print('판정 3 더해진다');ci(h(5)-h(4),'신호+피로 - 감각 피로');ci(h(5)-h(1),'신호+피로 - 끝 신호')
print('판정 4 길이를 바꾼 덕분');ci(h(5,FAR)-h(5,FAR,1),'신호+피로 3·4·11·12틱: 다름 - 7틱')
print('보조');ci(h(3)-h(0),'변화 감지 - 없음');ci(h(7)-h(4),'변화+피로 - 감각 피로')
for a in (1,4,5): ci(h(a,FAR)-h(a,FAR,1) if a!=5 else h(a,SEEN)-h(a,HELD),(N[a]+' 3·4·11·12틱: 다름 - 7틱') if a!=5 else '신호+피로: 겪은 - 겪지 않은')
for a in (0,1,3,4,5,6,7):
    ci(2*h(a,HELD,0,2048,2)-h(a,HELD,0,2048,1),N[a]+' 겪지 않은 길이 갈래');ci(2*h(a,LONG,0,2048,2)-h(a,LONG,0,2048,1),N[a]+' 16·20틱 갈래')
for a in (0,1,4): ci(h(a,[7])-h(a,[7],1),N[a]+' 7틱: 다름 - 7틱')
ci(h(5,[7])-h(5,[7],1),'신호+피로 7틱: 다름 - 7틱')
print('2부 · 12틱 훈련·검사 256시드');R={}
for r in T:
    if r[4]=='12' and r[5]=='12': R.setdefault(int(r[3]),[]).append((int(r[1]),[float(x) for x in r[6:]]))
R={k:np.array([v for _,v in sorted(a)]) for k,a in R.items()}
for a in (0,1,4,6): v=R[a].mean(0);print('  %-10s 둘 다 %.1f%% 전환 %.1f%% 맞음 %.1f%% 반복 %.1f%% 전환 중 맞음 %d/%d 수정 %.0f'%((N[a],)+tuple(100*v[:4])+(round(2*R[a][:,2].sum()),round(2*R[a][:,1].sum()),v[4])))
for a in (0,1,4): ci(2*R[a][:,2]-R[a][:,1],'가설1 갈래 '+N[a])
ci(R[1][:,0]-R[0][:,0],'가설2 끝 신호 - 없음');ci(R[4][:,0]-R[0][:,0],'가설3 감각 피로 - 없음');ci(R[4][:,0]-R[6][:,0],'가설3 감각 피로 - 엉뚱한 피로');ci(R[4][:,0]-R[1][:,0],'보조 감각 피로 - 끝 신호')
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['part','seed','always7','method','epoch','test_L']+Q)
    for r in V: w.writerow([1]+r[1:])
    for r in T: w.writerow([2,r[1],0,r[3],512,r[5]]+r[6:])
