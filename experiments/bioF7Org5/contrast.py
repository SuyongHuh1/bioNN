"""Exploratory matched comparison. No additional training."""
import numpy as np, lzma, csv
from pathlib import Path
b=lzma.decompress(Path('raw.xz').read_bytes())
rows=[]
for i in range(4):
    x=np.frombuffer(b,'u1',5*512*64,i*(768+5*512*64)+768).reshape(5,32,4,4,64)
    for name,a in zip(['F','S21','M21','S29','M29'],x):
        local=np.unpackbits(a[...,:32],axis=-1,bitorder='little').reshape(32,4,4,8,32)[...,4:,:].mean(-2)
        for site,r in [('local',local),('read',a[...,32:]/8)]:
            C=np.einsum('pcbi,b->pci',r,[1,-1,-1,1])
            u,v=[C[np.arange(32)//4%2==f].mean(0) for f in range(2)]
            energy=np.mean(C*C)
            dot=(u*v).mean()
            ratio=dot/energy if energy else float('nan')
            rows.append([89030+i,name,site,dot,energy,ratio])
            if name=='M29':print(rows[-1])
with open('contrast.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['seed','arm','site','dot','power','normalized'])
    w.writerows(rows)
for site in ['local','read']:
    print(site,np.mean([r[3:] for r in rows if r[1:3]==['M29',site]],0))
