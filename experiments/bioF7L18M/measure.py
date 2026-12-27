"""Generate compressed full-state records and paired distances."""
from pathlib import Path
import numpy as np, csv, sys, lzma
def states(s):
    path=Path(str(s)+'.xz')
    buf=lzma.decompress(path.read_bytes())
    port=np.frombuffer(buf,'u1',512).astype(bool)
    rd=np.frombuffer(buf,'<u2',32,512)
    assert not port[rd].any()
    a=np.unpackbits(np.frombuffer(buf,'u1',offset=576),bitorder='little').reshape(576,46,512)
    return a,rd,~port

def metrics(x):
    # history, current, time, cell. Euclidean square equals Hamming on binary activity.
    x=x.astype(np.float64)
    d=x-x[:,np.arange(16)^2]
    p=x-x[np.arange(32)^2]
    D=(d*d).mean((0,1,3));P=(p*p).mean((0,1,3))
    H=2*x.var(0,ddof=1).mean((0,2))
    G=((d.sum(0)**2-(d*d).sum(0))/(32*31)).mean((0,2))
    assert np.all(G<=D+1e-10)
    return np.array([D,P,H,G]).T
def feat(x,rd):
    return x[:,-8:,rd].sum(1)/8
if __name__=='__main__':
    with open('time.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['seed','cells','tick','D','P','H','G'])
        for s in range(89030,89034):
            a,rd,keep=states(s)
            x=a[:512].reshape(32,16,46,512)
            assert np.all(x[:,:,4:28,~keep]==x[0,0,4,~keep])
            assert np.all(x[:,:,:4,~keep]!=x[:,np.arange(16)^2,:,:][:,:,:4,~keep])
            for t,r in enumerate(metrics(x[...,keep])):w.writerow([s,keep.sum(),t,*r])
            w.writerow([s,len(rd),'read',*metrics(feat(a[:512],rd).reshape(32,16,1,32))[0]])
