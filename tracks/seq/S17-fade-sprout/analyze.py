import numpy as np,os,glob
np.set_printoptions(suppress=True,linewidth=200)
L=[l.strip().split(',') for f in sorted(glob.glob(os.environ.get('RAW','raw')+'/t_*.csv')) for l in open(f)]
def g(k,a,m=None):
    v=sorted((int(l[1]),l) for l in L if l[0]==k and l[3]==a and (m is None or l[4]==m));return np.array([[float(x) for x in l[4 if k=='A' else 5:]] for _,l in v])
def ci(d,t,s=100,u='%p'): d=np.array(d)*s;print('   %s %+.1f ± %.1f%s (n%d)'%(t,d.mean(),3.5*d.std(ddof=1)/len(d)**.5,u,len(d)))
N=['0 없음','1 약해짐','2 약해짐+새 연결','3 아무거나 약해짐','4 아무거나+새 연결']
A=[g('A',str(a)) for a in range(5)]
print('A 뒤: 회상, 완전회상(/2), F1, 남은 연결, 쓰인 연결, 활동률, 학습 쓰기, 약해진 횟수, 새 연결 | 회상 곡선 1,4,16,64,256,512회')
for a in range(5): print('  ',N[a],A[a].mean(0).round(3))
print('가설1')
for a in (1,2,3,4): ci(A[a][:,0]-A[0][:,0],N[a]+' - 없음: 회상')
ci(A[2][:,0]-A[4][:,0],'2 - 4: 회상');ci(A[2][:,4]-A[0][:,4],'2 - 0: 쓰인 연결 수',1,'개');ci(A[2][:,4]-A[4][:,4],'2 - 4: 쓰인 연결 수',1,'개')
for m,n in (('1','같은 자극 B'),('2','새 자극 B')):
    B=[g('B',str(a),m) for a in range(5)];print(n,'뒤: A,완전,B,완전,F1A,F1B,남은 연결,A길,B길,겹침,A길 중 남은 것 | A길 중 겹침%, 남은%')
    for a in range(5): b=B[a];print('  ',N[a],b[:,:11].mean(0).round(3),(100*(b[:,9]/b[:,7]).mean()).round(1),(100*(b[:,10]/b[:,7]).mean()).round(1),'둘 다 완전',int(((b[:,1]==2)&(b[:,3]==2)).sum()))
    print('가설2')
    for a in (1,2,3,4): ci(B[a][:,0]-B[0][:,0],N[a]+' - 없음: A')
    ci(B[2][:,0]-B[4][:,0],'2 - 4: A');ci(B[2][:,2]-B[0][:,2],'2 - 0: B');ci(B[2][:,9]/B[2][:,7]-B[0][:,9]/B[0][:,7],'2 - 0: 길 겹침 비율')
