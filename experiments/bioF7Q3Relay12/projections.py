import csv
from pathlib import Path
import numpy as np
for block in (488,489):
    samples=[]
    for i in range(block*1000,block*1000+16):
        for row in csv.reader(Path(f'{i}.txt').read_text().splitlines()):
            if row[:2]==['row','diff'] and row[3:5]==['40','0']:
                x=np.array(row[5:],float)
                samples.append([i,int(row[2]),*x[:6],*x[13::2]])
    data=np.array(samples)
    np.savetxt(f'conflict{block}.csv',data,delimiter=',',header='seed,id,correct,wrong,predB,realB,firstC,firstW,P,B,A,g,other',comments='',fmt=['%d']*8+['%.6f']*5)
    _,_,c,w,p,b,tc,tw=data[:,:8].T
    M=data[:,8:]
    print(block,'P B A g other | P+B >0 | total <0 | P+B >0 and total <0 | wrong first incl alone')
    for label,idx in [('all',c>=0),('strong',b>p),('strong_wrong',(b>p)&(w>c)),('strong_hit',(b>p)&(c>w)),('wrong',w>c)]:
        z=M[idx];pb=z[:,:2].sum(1);v=z.sum(1)
        print(label,len(z),np.round(z.mean(0),5),int(sum(pb>0)),int(sum(v<0)),int(sum((pb>0)&(v<0))),int(sum(tw[idx]<tc[idx])))
    # SVD on centered trial-by-source matrix. PC1 sign chosen for positive B loading.
    D=M-M.mean(0)
    U,s,Vt=np.linalg.svd(D,full_matrices=False)
    pc=Vt[0]*np.sign(Vt[0,1])
    print('PC1 loadings',np.round(pc,4),'variance fractions',np.round(s**2/(s@s),4))
    print('margin variance shares',np.round((D.T@D).sum(1)/np.sum(D.sum(1)**2),4))
