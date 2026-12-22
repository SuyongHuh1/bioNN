import csv,glob
import numpy as np
N=['0 매 틱·고정','1 바뀔 때·고정','2 아무 틱·고정','3 따로 자람','4 무리로 자람','5 무리+억제','6 아무거나','7 따로 옮기기','8 무리로 옮기기','9 아무 옮기기']
R=[l.strip().split(',') for f in sorted(glob.glob('raw/*.csv')) for l in open(f)];A={};B={}
for r in R:
    if r[0]=='A': A.setdefault(int(r[2]),[]).append((int(r[1]),[float(x) for x in r[3:]]))
    else: B.setdefault((int(r[2]),int(r[3])),[]).append((int(r[1]),[float(x) for x in r[4:]]))
A={k:np.array([v for _,v in sorted(a)]) for k,a in A.items()};B={k:np.array([v for _,v in sorted(a)]) for k,a in B.items()}
# A: 다음 하나, 배우기 전 발화, 뒤 발화, 앞뒤 무리 닮음, 감각 수정, 안쪽 수정
# B: 닮음(B 전), 닮음(B 뒤), 몫 전, 몫 뒤, A 무리 유지, A, B, 발화, 감각 수정
def ci(d,t,s=100,u='%p'):
    d=np.array(d)*s;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5
    print('   %s %+.2f [%.2f, %.2f]%s (n%d)'%(t,m,m-e,m+e,u,len(d)))
print('A 직후: 다음 하나 %, 안쪽 발화 전→뒤, 감각 수정, 안쪽 수정')
for g in range(10): v=A[g].mean(0);print('  %-12s %.1f%% %.0f→%.0f %.0f %.0f'%(N[g],100*v[0],v[1],v[2],v[4],v[5]))
for m,n in ((1,'B1 같은 자극'),(2,'B2 새 자극')):
    print(n,'뒤: 무리 닮음 전→뒤, A 세포 몫 뒤, A 무리 유지 | A %, B %, 작은 쪽 %, 둘 다 만점 | 감각 수정')
    for g in range(10): b=B[g,m];v=b.mean(0);print('  %-12s %.3f→%.3f %.3f %.3f | %.1f %.1f %.1f %d | %.0f'%(N[g],v[0],v[1],v[3],v[4],100*v[5],100*v[6],100*np.minimum(b[:,5],b[:,6]).mean(),((b[:,5]==1)&(b[:,6]==1)).sum(),v[8]))
C={3:6,4:6,5:6,7:9,8:9}
print('판정 1 무리의 닮음 (낮을수록 갈라짐)')
for g in (4,5,8,3,7):
    print('  ',N[g],'' if g in (4,5,8) else '(보조)')
    for m in (1,2): ci(B[g,m][:,1]-B[1,m][:,1],'B%d - 고정'%m,1,'');ci(B[g,m][:,1]-B[C[g],m][:,1],'B%d - 대조'%m,1,'')
print('판정 2 B2 뒤 A')
for g in (4,5,8,3,7): print('  ',N[g],'' if g in (4,5,8) else '(보조)');ci(B[g,2][:,5]-B[1,2][:,5],'A - 고정');ci(B[g,2][:,5]-B[C[g],2][:,5],'A - 대조')
print('판정 3 배우는 순간');ci(B[1,2][:,5]-B[0,2][:,5],'B2 뒤 A: 바뀔 때 - 매 틱');ci(B[1,2][:,5]-B[2,2][:,5],'B2 뒤 A: 바뀔 때 - 아무 틱');ci(B[1,2][:,6]-B[0,2][:,6],'B2: 바뀔 때 - 매 틱')
print('보조');ci(A[1][:,0]-A[0][:,0],'A 직후: 바뀔 때 - 매 틱');ci(A[1][:,0]-A[2][:,0],'A 직후: 바뀔 때 - 아무 틱')
ci(B[1,1][:,5]-B[0,1][:,5],'B1 뒤 A: 바뀔 때 - 매 틱');ci(B[1,1][:,5]-B[2,1][:,5],'B1 뒤 A: 바뀔 때 - 아무 틱')
mn=lambda g,m:np.minimum(B[g,m][:,5],B[g,m][:,6])
for m in (1,2): ci(mn(1,m)-mn(0,m),'B%d 작은 쪽: 바뀔 때 - 매 틱'%m)
ci((A[1][:,0]-B[1,2][:,5])-(A[0][:,0]-B[0,2][:,5]),'B2로 잃은 양: 바뀔 때 - 매 틱')
for g in (3,4,5,7,8): ci(A[g][:,0]-A[1][:,0],'A 직후: '+N[g]+' - 고정');ci(B[g,2][:,6]-B[1,2][:,6],'B2: '+N[g]+' - 고정')
print('시드별 상관 (B2): 무리 닮음과 A가 남은 양')
for g in (1,4,5,8):
    x=B[g,2][:,1];y=B[g,2][:,5]-A[g][:,0];print('  ',N[g],'%.2f'%np.corrcoef(x,y)[0,1])
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('seed method B sim_before sim_after share_before share_after A_group_kept A_after B_after B_firing writes_B A_initial'.split())
    a={(r[1],r[2]):r[3] for r in R if r[0]=='A'};[w.writerow(r[1:]+[a[r[1],r[2]]]) for r in R if r[0]=='B']
