import subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
SD=range(80950,80962)
def one(a): return subprocess.run(['/tmp/r5/n']+[str(x) for x in a],capture_output=True,text=True).stdout.split()
def go(t,*k,SD=SD):
    with ThreadPoolExecutor(2) as p: o=list(p.map(one,[[s,"FZ",.2,"G0",3,"G1",3,"G2",3,"VL",1]+list(k) for s in SD]))
    d=[{l.split(',')[0]:l.split(',')[2:] for l in r} for r in o];f=lambda c:np.array([[[float(y) for y in x.split('/')] for x in e[c]] for e in d]).sum(1).mean(0);A=lambda c:np.array([[float(x) for x in e[c]] for e in d])
    U=A('U').mean(0);print('%-26s 단서 0/1/2 감각 %.1f %.1f %.1f (두걸음 %.1f %.1f %.1f) 무리 %.1f %.1f %.1f | 직후 %.2f | 연결 %.0f(출구 %.0f 입구 %.0f) 수정 %.0fk'%((t,)+tuple(f('S%d'%i)[0] for i in range(3))+tuple(f('S%d'%i)[1] for i in range(3))+tuple(f('C%d'%i)[0] for i in range(3))+(A('I').mean(),U[0],U[1],U[3],U[2]/1000)))
    D=A('D').mean(0);print('      자극 %.0f개: 세포 하나가 켜지는 자극 %.2f, 켜진 세포 %.0f, 전용 비율 %.2f, 자극당 세포 %.1f'%tuple(D))
    K=A('K').mean(0);print('      처음 보는 것 가르기 %.2f (닮음 %.2f) | 여러 자극에 켜지는 세포 %.0f 중 조각 세포 %.2f'%(K[0],K[1],K[3],K[2]))
    for i in (1,2): g=A('G%d'%i).mean(0);print('      변형 %d: 틱별 같은 %.2f %.2f %.2f 다른 %.2f %.2f %.2f | 알아봄 %.2f'%((i,)+tuple(g[:3])+tuple(g[4:7])+(g[8],)),flush=True)
