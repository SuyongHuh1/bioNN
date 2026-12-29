import json,os,numpy as np
from collections import defaultdict
D=defaultdict(dict)
for f in ('cg1.json','cg2.json'):
    if os.path.exists(f):
        for j,o in json.load(open(f)): D[tuple(j[1:])][j[0]]=o
for k,r in D.items():
    S=sorted(r); a=np.array([r[s][1]['KD'] for s in S]); m=np.array([r[s][3]['KD'] for s in S]); b=np.array([r[s][6]['KD'] for s in S]); f=lambda i,q: np.mean([r[s][i][q] for s in S])
    print('K',k[1],'E',k[4],'AlOx' if k[5] else '이상적','n',len(S),'\n   10%:',a.mean(0).round(3),'순도 %.2f'%f(1,'pur'),'\n   40%:',m.mean(0).round(3),'\n   끝: ',b.mean(0).round(3),'순도 %.2f 정답 %.3f->%.3f rho %.2f'%(f(6,'pur'),f(1,'ok'),f(6,'ok'),f(6,'rho')),'\n   끝 넷 이상 평균 %.3f 최대 %.3f | 한 종류 평균 %.3f 최소 %.3f | 오른 시드 %d/%d'%(b[:,3:].sum(1).mean(),b[:,3:].sum(1).max(),b[:,0].mean(),b[:,0].min(),(b[:,0]>a[:,0]).sum(),len(S)),'합',b.sum(1).round(2).min())
