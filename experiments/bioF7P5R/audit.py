"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 원자료에서 다시 읽어 판정 구간을 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
from math import sqrt
from statistics import mean,stdev
U=range(123000,123128);C='same-fixed same-err big2-own big2-err rand-err part-fixed part-own part-err part-err-reach16 part-err-fire'.split()
def rd(c,u):
    L={}
    for l in open('raw/%s_%d.csv'%(c,u)): p=l.rstrip().split(',');L[p[0]]=p[2:]
    assert len(L['N'])==32;f=lambda k:sum(float(x[:x.index('/')]) for x in L[k]);b=[float(i) for i,n in list(zip(L['I'],L['N']))[24:] if int(n)<12]
    return {'n':L['N'],'s0':f('S0'),'s1':f('S1'),'y':100*float(L['G1'][8]),'new':100*float(L['K'][0]),'part':100*float(L['K'][2]),'b':100*mean(b) if b else None}
O={(c,u):rd(c,u) for c in C for u in U};assert all(O[c,u]['n']==O['rand-err',u]['n'] for c in C for u in U)
D=lambda a,b,k:[O[a,u][k]-O[b,u][k] for u in U if O[a,u][k] is not None];e='part-err';p='%p'
Q=[('1 똑같은 경험, 담긴 수: 어긋남-안 배움',D('same-err','same-fixed','s0'),''),('2 스친 일 직후: 어긋남-안 배움',D('same-err','same-fixed','b'),p),('3 큰 회로 2개 바뀜, 담긴 수: 어긋남-제 모양',D('big2-err','big2-own','s1'),''),('4a 조각, 알아봄: 어긋남-안 배움',D(e,'part-fixed','y'),p),('4b 조각, 담긴 수: 어긋남-안 배움',D(e,'part-fixed','s1'),''),('5 조각 세포: 어긋남-안 배움',D(e,'part-fixed','part'),p),('6a 담긴 수: 닿는 범위 절반-전체',D('part-err-reach16',e,'s1'),''),('6b 조각 세포: 닿는 범위 절반-전체',D('part-err-reach16',e,'part'),p),('7a 처음 보는 것: 켜질 때도-배울 때만',D('part-err-fire',e,'new'),p),('7b 조각 세포: 켜질 때도-배울 때만',D('part-err-fire',e,'part'),p),('8 담긴 수: 조각-무작위',D(e,'rand-err','s1'),'')]
T=open('summary.txt').read()
for a,x,z in Q: m=mean(x);h=3.5*stdev(x)/sqrt(len(x));v='   %s %+.3f [%.3f, %.3f]%s (n%d)'%(a,m,m-h,m+h,z,len(x));assert v in T,v
print(len(O),'파일 불변 조건 통과, 사전 판정 구간',len(Q),'개 일치')
