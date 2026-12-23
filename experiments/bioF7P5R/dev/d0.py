# 새 입구 규칙의 점검: 세 규칙을 같은 시드에서 견준다
import subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
def one(a): return subprocess.run(['/tmp/r5/n']+[str(x) for x in a],capture_output=True,text=True).stdout.split()
T=['FZ',.2,'G0',3,'G1',3,'G2',3]
for m,ne,ov,vl,ns in ((512,32,4,0,24),(512,32,4,2,24),(512,128,5,1,24),(2048,32,4,0,12),(2048,32,4,1,12),(2048,32,4,2,12),(2048,128,5,1,8)):
    print('=== 세포 %d, 경험 %d, 배울 때 바뀜 %d (시드 %d개)'%(m,ne,vl,ns),flush=True);B=None
    for nm,e in (('안 배움',[]),('모으기',['EI',.1]),('어긋남',['EI',.1,'EM',1])):
        with ThreadPoolExecutor(2) as p: o=list(p.map(one,[[s]+T+['MA',m,'NE',ne,'OV',ov,'VL',vl]+e for s in range(80970,80970+ns)]))
        d=[{l.split(',')[0]:l.split(',')[2:] for l in r} for r in o];N=np.array([[int(x) for x in q['N']] for q in d]);X=np.array([[[float(y) for y in x.split('/')] for x in q['S%d'%min(vl,1)]] for q in d]);I=np.array([[float(x) for x in q['I']] for q in d]);U=np.array([[float(x) for x in q['U']] for q in d]).mean(0)
        f=lambda Y,a,b,m=slice(None):100*Y[:,m][(N[:,m]>=a)&(N[:,m]<b)].mean();l=slice(-ne//4,None);y=np.mean([float(q['G1'][8]) for q in d])
        print('  %-6s 담긴 %.1f 두걸음 %.1f | 횟수별 2-11 %.0f 12-31 %.0f 32-79 %.0f 80- %.0f | 뒤 1/4 직후 스친 %.0f 중간 %.0f | 첫 1/4 자주 %.0f | 알아봄 %.0f | 연결 끼리 %.0f 모두 %.0f'%(nm,X[:,:,0].sum(1).mean(),X[:,:,1].sum(1).mean(),f(X[:,:,0],2,12),f(X[:,:,0],12,32),f(X[:,:,0],32,80),f(X[:,:,0],80,257),f(I,2,12,l),f(I,12,80,l),f(X[:,:,0],80,257,slice(0,ne//4)),100*y,U[0],U[0]+U[1]+U[3]),flush=True)
