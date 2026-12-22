import numpy as np,os,glob
W=os.environ.get('RAW','raw')
def ci(d,t,s=100,u='%p'): d=np.array(d)*s;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5;print('   %s %+.2f ± %.2f%s [%.2f, %.2f] (n%d)'%(t,m,e,u,m-e,m+e,len(d)))
for k,kn in (('0','과제 A'),('1','과제 X')):
    L=[l.strip().split(',') for f in sorted(glob.glob(W+'/u%s_*.csv'%k)) for l in open(f)]
    g=lambda m,q='S',c='1024':np.array([[float(x) for x in l[4:]] for l in L if l[0]==q and l[2]==m and (q=='B' or l[3]==c)])
    print('=====',kn);E={m:g(m) for m in '025'};B={m:g(m,'B') for m in '025'}
    for m,n in (('0','없앰 없음'),('2','규칙2'),('5','규칙4')): print('  %s 시드 %d 회상 %.1f%% 완전 %.2f/2 F1 %.3f 남은 %.0f개 (%.1f%%) 가운데뒤 %.1f%% | 새 순서 뒤: 옛 %.1f%% 새 %.1f%%'%(n,len(E[m]),100*E[m][:,0].mean(),E[m][:,1].mean(),E[m][:,2].mean(),E[m][:,3].mean(),100*E[m][:,3].mean()/12288,100*E[m][:,9].mean(),100*B[m][:,0].mean(),100*B[m][:,1].mean()))
    for m,n in (('2','규칙2'),('5','규칙4')):
        ci(E[m][:,0]-E['0'][:,0],n+' - 없앰 없음: 회상');ci(E[m][:,2]-E['0'][:,2],n+': F1');ci(E[m][:,9]-E['0'][:,9],n+': 가운데 뒤 정답')
        ci(B[m][:,0]-B['0'][:,0],n+' 새 순서 뒤 옛 회상');ci(B[m][:,1]-B['0'][:,1],n+' 새 순서 회상')
