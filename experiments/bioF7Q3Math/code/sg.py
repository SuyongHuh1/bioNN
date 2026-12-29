import json,numpy as np
from collections import defaultdict
D=defaultdict(list)
for j,o in json.load(open('g1.json')): D[tuple(j[1:])].append(o)
for k,r in D.items():
    print('==',k,'n',len(r)); 
    for i in range(len(r[0])):
        f=lambda q: np.mean([x[i][q] for x in r])
        print(r[0][i]['tag'],' '.join('%s %.3f'%(q,f(q)) for q in ('ok','ans','cells','wmem','known','pur','rho','rho0','meas','kap','eta','same','oth','raw')))
    i=-1; print(' 예측 rho*kappa %.3f'%np.mean([x[i]['rho']*.809 for x in r]))
# growth pooled over snapshots during life by member count
bins=['1','2','3-4','5-8','9-16','17-32','33+']
for k,r in D.items():
    G=np.zeros((7,4))
    for x in r:
        for sn in x[1:6]:
            for b,(n,kn,w,p) in enumerate(sn['grow']):
                if n>0: G[b]+=[n,n*kn,n*w if w>=0 else 0,n*p]
    print(k,[(bins[b],int(G[b,0]),round(G[b,1]/max(1,G[b,0]),2),round(G[b,3]/max(1,G[b,0]),2)) for b in range(7)])
