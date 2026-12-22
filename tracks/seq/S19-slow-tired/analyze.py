import numpy as np,os,glob
L=[l.strip().split(',') for f in sorted(glob.glob(os.environ.get('RAW','raw')+'/v_*.csv')) for l in open(f)]
def ci(d,t,s=100,u='%p'): d=np.array(d)*s;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.1f ± %.1f%s (n%d)'%(t,m,e,u,len(d)))
A=[np.array([[float(x) for x in l[3:]] for l in L if l[0]=='A' and l[2]==str(a)]) for a in range(3)]
N=['없음','쓰인 세포가 지침','엉뚱한 세포가 지침']
for a in range(3): m=A[a].mean(0);print('%s: A 회상 지친 채 %.1f%% 쉰 뒤 %.1f%% 안쪽 발화 지친 채 %.0f 쉰 뒤 %.0f 최대 피로 %.1f'%(N[a],100*m[0],100*m[1],m[3],m[4],m[6]))
print('판정3');ci(A[1][:,1]-A[0][:,1],'지침 - 없음: 쉰 뒤 A');ci(A[2][:,1]-A[0][:,1],'엉뚱 - 없음: 쉰 뒤 A')
def g(a,gap,m):
    if a==0: gap='0'
    return np.array([[float(x) for x in l[5:]] for l in L if l[0]=='B' and l[2]==str(a) and l[3]==gap and l[4]==m])
for gap in '014':
  for m,mn in (('1','같은 자극 B'),('2','새 자극 B')):
    B=[g(a,gap,m) for a in range(3)];print('=====쉼',gap,'×1024',mn,'(주 판정)' if gap=='1' else '(보조)')
    for a in range(3): v=B[a].mean(0);print('  %s: A 세포 몫 %.1f%% 안쪽 발화 %.0f | A %.1f%% B %.1f%% 둘 다 완전 %d | 감각발 %.0f개 되돌림 A %.1f B %.1f | 안쪽발 %.0f개 되돌림 A %.1f B %.1f'%(N[a],100*v[0],v[4],100*v[6],100*v[8],((B[a][:,7]==2)&(B[a][:,9]==2)).sum(),v[10],100*v[11],100*v[12],v[13],100*v[14],100*v[15]))
    for a,b,t in ((1,0,'지침 - 없음'),(1,2,'지침 - 엉뚱')): ci(B[a][:,0]-B[b][:,0],t+': A 세포 몫');ci(B[a][:,6]-B[b][:,6],t+': A 회상');ci(B[a][:,8]-B[b][:,8],t+': B 회상')
    for a in (0,1): ci(B[a][:,11]-B[a][:,6],N[a]+' 감각발 되돌림 이득 A');ci(B[a][:,14]-B[a][:,6],N[a]+' 안쪽발 되돌림 이득 A')
