import subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
SD=range(80600,80616)
def one(a): return subprocess.run(['/tmp/l5/l']+[str(x) for x in a],capture_output=True,text=True).stdout.split()
def go(t,*k,NE=64,SD=SD,hist=True):
    with ThreadPoolExecutor(2) as p: o=list(p.map(one,[[s,'LC',0,'SP',0,'S0',1,'NE',NE,'OV',5,'GR',1,'MO',2,'GA',.3,'DEL',.02]+list(k) for s in SD]))
    B=[];X=[];T=[];N=[];I=[];H=[]
    for r in o:
        d={l[0]:l.split(',') for l in r}
        v=[[float(q) for q in c.split('/')] for c in d['S'][4:]];X.append([a[0] for a in v]);T.append([a[1] for a in v])
        B.append([int(a) for a in d['B'][2:]]);N.append([int(a) for a in d['N'][2:]]);I.append([float(a) for a in d['I'][2:]]);H.append([int(a)+int(b) for a,b in zip(d['H'][2:],d['V'][2:])])
    X,T,N,I=map(np.array,(X,T,N,I));old=np.arange(NE)<NE-8
    mid=((X[:,old]>.2)&(X[:,old]<.8)).mean();b=[X[:,old][(N[:,old]>=lo)&(N[:,old]<hi)].mean() for lo,hi in ((2,5),(5,12),(12,32),(32,80),(80,257))]
    print('%-26s 합 %.1f 두걸음 %.1f | 직후(뒤 16) %.2f | 2-4번 %.2f 5-11 %.2f 12-31 %.2f 32-79 %.2f 80- %.2f | 어중간 %.2f'%(t,X.sum(1).mean(),T.sum(1).mean(),I[:,-16:].mean(),*b,mid),flush=True)
    if hist: h=np.sum(H,0);print('     속도칸(1.5칸씩, ‰) %s | 연결 %d'%(' '.join('%.0f'%(1000*a/h.sum()) for a in h.reshape(-1,3).sum(1)),h.sum()/len(o)),flush=True)
    q=np.mean([[float(x) for x in l.split(',')[2:]] for r in o for l in r if l[0]=='Q'],0);print('     오래가는 연결의 %.0f%%가 상위 1/4 세포에, 세포당 %.0f개, 빈 세포 %.0f'%(100*q[0],q[1],q[2]));a=np.arange(NE)>=NE-NE//4;B=np.array(B).sum(0);print('     남은 연결 %.0f | 뒤 1/4 직후: 스친 %.2f 중간 %.2f 자주 %.2f'%(B[8:].sum()/len(o),*(I[:,a][(N[:,a]>=lo)&(N[:,a]<hi)].mean() for lo,hi in ((2,12),(12,80),(80,257)))));print('     빠름·중간·거의안풀림 %s%% | 느린 연결 가운데 스친 경험만 %.0f%%, 자주 겪은 것 닿음 %.0f%%'%(' '.join('%.0f'%(100*a/B[8:].sum()) for a in B[8:]),100*B[1]/max(1,B[:8].sum()),100*B[4:8].sum()/max(1,B[:8].sum())),flush=True)
    return X,T,N,I,np.array(H)
