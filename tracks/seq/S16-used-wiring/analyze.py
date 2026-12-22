import numpy as np,os,glob
np.set_printoptions(suppress=True,linewidth=200)
L=[l.strip().split(',') for f in sorted(glob.glob(os.environ.get('RAW','raw')+'/g_*.csv')) for l in open(f)]
def g(k,f,s): return {l[1]:np.array([float(x) for x in l[s:]]) for l in L if l[0]==k and all(l[i]==v for i,v in f.items())}
def ci(d,t): d=np.array(d)*100;print('    %s %+.1f ± %.1f (n%d)'%(t,d.mean(),3.5*d.std(ddof=1)/len(d)**.5,len(d)))
def col(a,c): return [a[s][c] for s in sorted(a)]
def m(a): return np.mean([a[s] for s in a],0).round(3)
for h,nm in (('0','단순'),('1','안쪽까지')):
    n=g('N',{2:h},3);print('=====',nm,'시드',len(n));print('온전: 회상, 완전회상(/2), 남은 연결, 세진 연결, 감각연결, 쓰인 연결, 그중 감각, F1',m(n))
    print('쓰인 비율 %.1f%%  세진 비율 %.2f%%'%(100*np.mean([v[5]/v[2] for v in n.values()]),100*np.mean([v[3]/v[2] for v in n.values()])))
    print('남긴 연결만으로: 개수, 회상, 완전회상(/2), F1')
    for q in ('used','cell','strong'):
        for f in ('1','0.7','0.5','0.35','0.25','0.125'): print('  ',q,f,m(g('K',{2:h,3:q,4:f},5)))
    for q in ('grown','growncell','both'): print('  ',q,m(g('K',{2:h,3:q},5)))
    k=lambda q:np.array(col(g('K',{2:h,3:q,4:'1'},5),1));full=np.array(col(n,0))
    print('  가설1');ci(k('used')-full,'쓰인 것만 - 온전');ci(k('used')-k('cell'),'쓰인 것만 - 무작위 짝')
    print('  가설2');ci(k('grown')-k('growncell'),'세진 것만 - 무작위 짝');ci(k('grown')-full,'세진 것만 - 온전')
    for b,bn in (('1','같은 자극 B'),('2','새 자극 B')):
        B=g('B',{2:h,3:b},4);print('  ',bn,'| A,완전,B,완전 | 쓰인A 쓰인B 겹침 | 바뀐 것: A길 안,밖 | 되돌린 뒤 (A,B): 안, 밖, 무작위(안 수), 무작위(밖 수), 전부');print('    ',m(B))
        c=lambda i:np.array(col(B,i));print('  가설3');ci(c(9)-c(13),'A길 안 - 무작위 같은 수: A');ci(c(9)-c(0),'A길 안 - 그대로: A');ci(c(11)-c(0),'A길 밖 - 그대로: A');ci(c(11)-c(15),'A길 밖 - 무작위 같은 수: A');ci(c(9)-c(11),'A길 안 - 밖: A')
        F=[g('F',{2:h,3:b,4:str(r)},5) for r in range(4)];mn=[np.minimum(col(x,1),col(x,3)) for x in F]
        print('  고정하고 B 학습: 고정수,A,완전,B,완전,F1A,F1B,도달,쓰기 | min(A,B) | 둘 다 완전');
        for r,rn in enumerate(('없음','쓰인 것','세진 것','무작위 짝')): print('    ',rn,m(F[r]),mn[r].mean().round(3),sum(v[2]==2 and v[4]==2 for v in F[r].values()))
        print('  가설4');ci(mn[1]-mn[0],'쓰인 것 - 없음: min');ci(mn[1]-mn[3],'쓰인 것 - 무작위 짝: min');ci(np.array(col(F[1],3))-col(F[0],3),'쓰인 것 - 없음: B');ci(np.array(col(F[1],1))-col(F[0],1),'쓰인 것 - 없음: A');ci(mn[2]-mn[0],'세진 것 - 없음: min');ci(mn[2]-mn[3],'세진 것 - 무작위 짝: min')
