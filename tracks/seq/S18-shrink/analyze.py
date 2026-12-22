import numpy as np,os,glob
np.set_printoptions(suppress=True,linewidth=200)
W=os.environ.get('RAW','raw');N=['없앰 없음','1 보탬','2 +받는 세포 쓸모','3 아무거나','2 배움 멈춤','4 +군더더기','4 배움 멈춤']
def ci(d,t,s=100,u='%p'): d=np.array(d)*s;print('   %s %+.1f ± %.1f%s (n%d)'%(t,d.mean(),3.5*d.std(ddof=1)/len(d)**.5,u,len(d)))
for k,kn in (('0','과제 A: 012, 345'),('1','과제 X: 012, 315 (가운데 겹침)')):
    L=[l.strip().split(',') for f in sorted(glob.glob(W+'/u%s_*.csv'%k)) for l in open(f)]
    g=lambda m,c,q='S':np.array([[float(x) for x in l[4:]] for l in L if l[0]==q and l[2]==str(m) and l[3]==str(c)])
    print('=====',kn,'시드',len(g(0,0)));print('회상, 완전(/2), F1, 남은 연결, 쓰인 연결, 보내는 세포, 쓰인 세포, 활동률, 세기 합, 가운데까지 본 뒤 정답')
    for m in range(7):
        for c in (0,32,128,512,1024): print('  ',N[m],c,g(m,c).mean(0).round(3))
    E=[g(m,1024) for m in range(7)];Z=g(0,0)
    print('남은 비율(%)',[(100*(e[:,3]/12288).mean()).round(2) for e in E],'최소~최대 규칙4',E[5][:,3].min(),E[5][:,3].max())
    print('판정1 회상 유지');[ci(E[m][:,0]-E[0][:,0],N[m]+' - 없앰 없음: 회상') for m in range(1,7)];ci(E[5][:,2]-E[0][:,2],'4 - 없앰 없음: F1')
    print('판정2 스스로 멈춤: 512→1024회 남은 연결 변화율');[ci(E[m][:,3]/g(m,512)[:,3]-1,N[m],100,'%') for m in (1,2,4,5,6)]
    print('판정3 더 작음');ci(E[5][:,3]-E[2][:,3],'4 - 2: 남은 연결',1,'개')
    print('판정4 맥락');ci(E[5][:,9]-E[3][:,9],'4 - 아무거나: 가운데 뒤 정답');ci(E[5][:,0]-E[3][:,0],'4 - 아무거나: 회상')
    print('보조: 그 뒤 새 순서를 배우면 (옛 회상, 새 회상, 새 완전/2)');[print('  ',N[m],g(m,0,'B').mean(0).round(3)) for m in (0,2,3,5)]
