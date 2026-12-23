import subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
def c1(a): return [l.split(',') for l in subprocess.run(['./limited']+[str(x) for x in a],capture_output=True,text=True).stdout.split()]
SD=range(80424,80448)
def q(t,NE,*k):
    with ThreadPoolExecutor(2) as p: o=list(p.map(c1,[[s,'LC',0,'SP',0,'S0',1,'DEL',0,'NE',NE,'OV',5]+list(k) for s in SD]))
    x=np.array([[[float(v) for v in c.split('/')] for c in l[4:]] for r in o for l in r if l[0]=='S' and l[2]==str(NE-1) and l[3]=='0']);u=np.array([[int(v) for v in l[2:]] for r in o for l in r if l[0]=='C'])
    print('%-24s 경험 %d: 한걸음 합 %.1f 두걸음 %.1f | 쓰인 연결 세포끼리 %.0f, 감각으로 %.0f, 경험당 %.0f'%(t,NE,x[:,:,0].sum(1).mean(),x[:,:,1].sum(1).mean(),*u.mean(0),u.sum(1).mean()/NE),flush=True)
for ne in (1,4,16,64): q('모두 이어질 수 있음',ne)
for cn in (24,48,96,192): q('세포마다 %d개'%cn,4,'CN',cn);q('세포마다 %d개'%cn,16,'CN',cn)
q('24개, M2048',16,'CN',24,'M',2048);q('48개, 감각 64개',16,'CN',48,'CV',64);q('감각 24개만',4,'CV',24);q('24개+감각24',4,'CN',24,'CV',24)
