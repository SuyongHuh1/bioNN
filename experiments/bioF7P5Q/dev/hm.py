import subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
SD=range(80930,80942)
def one(a): return subprocess.run(['/tmp/q5/mm']+[str(x) for x in a],capture_output=True,text=True).stdout.split()
def go(t,*k,SD=SD):
    with ThreadPoolExecutor(2) as p: o=list(p.map(one,[[s]+list(k) for s in SD]))
    d=[{l.split(',')[0]:l.split(',')[2:] for l in r} for r in o];N=np.array([[int(x) for x in q['N']] for q in d]);NE=N.shape[1];U=np.array([[int(x) for x in q['U']] for q in d]).mean(0)
    print('%s | 연결 %s'%(t,' '.join('%.0f'%u for u in U)))
    if 'G' in d[0]: g=np.nanmean([[float(x) for x in e['G']] for e in d],0);print('   같은 자극끼리/다른 자극끼리 닮음 A %.2f/%.2f B %.2f/%.2f | 알아봄 감각 %.2f A %.2f B %.2f'%tuple(g))
    for q,nm in enumerate(('A→감각','A 무리','B→감각','B 무리')):
        if 'S%d'%q not in d[0]: continue
        X=np.array([[[float(y) for y in x.split('/')] for x in e['S%d'%q]] for e in d]);I=np.array([[float(x) for x in e['I%d'%q]] for e in d]);a=np.arange(NE)<NE-8;l=np.arange(NE)>=NE-32
        f=lambda Y,m,lo,hi:Y[:,m][(N[:,m]>=lo)&(N[:,m]<hi)].mean()
        print('   %-8s 합 %.1f 두걸음 %.1f | 12-31 %.2f 32-79 %.2f 80- %.2f | 끝 직후 스친 %.2f 중간 %.2f'%(nm,X[:,:,0].sum(1).mean(),X[:,:,1].sum(1).mean(),*[f(X[:,:,0],a,*z) for z in ((12,32),(32,80),(80,257))],f(I,l,2,12),f(I,l,12,80)),flush=True)
