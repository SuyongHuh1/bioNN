"""Recompute all block masks with explicit constant and non-augmented mean."""
import csv
import numpy as np
rows=list(csv.reader(open('features.csv')))
masks=list(csv.DictReader(open('masks.csv')))
checks=0
for s in range(89030,89034):
    x=np.empty((32,32));y=np.empty((32,8),int);seq={}
    for kind,k,h,*r in rows:
        if int(k)!=s:continue
        if kind=='order':seq[int(h)]=bytes.fromhex(r[0])
        elif h=='0':x[int(r[0])]=np.array(list(r[2]),float)/8;y[int(r[0])]=list(r[1])
    for arm in ['C','CN','R','N','F']:
        mu=np.zeros(32);W=np.zeros((33,8));bias=int(arm in ('R','C'))
        for ph in range(2):
            for t,j in enumerate([None,*seq[ph]]):
                if t:
                    b=np.append(x[j]-mu,bias)
                    E=y[j]-b@W
                    W+=.05*np.outer(b,E)/max(1.,b@b/8)
                    if arm in ('CN','C') or (arm=='F' and not ph):mu+=(x[j]-mu)/256
                if t%16:continue
                scores=(x-mu)@W[:-1]+bias*W[-1]
                top=np.argsort(-scores,axis=1,kind='stable')[:,:4]
                good=np.take_along_axis(y,top,1).sum(1)==4
                pred=sum(1<<i for i in range(32) if good[i] and np.ptp(scores[i])>0)
                assert pred==int(masks[(s-89030)*514+ph*257+t//16][arm],16)
                checks+=1
print('Explicit-bias block masks matched:',checks)
