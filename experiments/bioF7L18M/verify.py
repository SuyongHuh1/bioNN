"""Explicit ordered-pair check using packed binary spikes, independent of variance identity."""
from measure import *
import itertools
stats=[];pairs=[]
for s in range(89030,89034):
    a,rd,keep=states(s)
    x=a[:512,:,keep].reshape(32,16,46,-1)
    v=np.packbits(x,axis=-1)
    def dist(q):return np.bitwise_count(v^q).sum(-1,dtype=np.uint16)
    D=dist(v[:,np.arange(16)^2]);P=dist(v[np.arange(32)^2])
    H=sum(dist(np.roll(v,k,axis=0)).astype('u4') for k in range(1,32))
    sums=np.stack([D,P],axis=-1)
    pairs.append(sums.astype('<u2').tobytes())
    G=np.zeros(46)
    for j in (0,1,4,5,8,9,12,13):
        u=x[:,j].astype(float)-x[:,j^2]
        g=u.transpose(1,0,2)@u.transpose(1,2,0)
        G+=g[:,~np.eye(32,dtype=bool)].mean(1)/8
    table=[r for r in csv.DictReader(open('time.csv')) if int(r['seed'])==s and r['tick']!='read']
    direct=np.stack([D.mean((0,1)),P.mean((0,1)),H.mean((0,1))/31,G],axis=1)/keep.sum()
    assert np.allclose(direct,np.array([[float(r[k]) for k in 'DPHG'] for r in table]),atol=1e-12,rtol=0)
    for t in (4,25,43):
        u=D[:,[0,1,4,5,8,9,12,13],t:t+3].mean(-1)/keep.sum()
        stats.append([s,t,int((u==0).sum()),*np.quantile(u,[.25,.5,.75])])
with open('pairs.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['seed','start','zero_of_256','Q1','median','Q3']);w.writerows(stats)
Path('paired.xz').write_bytes(lzma.compress(b''.join(pairs)))
print('all tick distances and cross-history products match')
