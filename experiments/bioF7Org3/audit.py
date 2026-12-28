import csv
from report import *
buf=np.frombuffer(lzma.decompress(Path('output.xz').read_bytes()),'u1').reshape(4,2,2,4,32,16)
checks=0
for si,s in enumerate(seeds):
    _,y,seq=data(s)
    idx,h=schedule(s,seq)
    for k,(a,c,rd,pr,x,obs) in enumerate(records(s)):
        z=np.concatenate([x.astype(float)/8,np.ones((32,16,1))],axis=-1)
        for f in range(2):
            for q in range(2):
                w=np.zeros((33,8))
                for j,p in zip(seq,h[:,f+1]):
                    b=z[p,j]
                    w+=.05*np.outer(b,y[j^(q*(p//2%2))]-b@w)/max(1,b@b/8)
                v=z@w
                out=np.where(np.ptp(v,axis=2)>0,(2**np.argsort(-v,axis=2,kind='stable')[:,:,:4]).sum(-1),0)
                assert np.array_equal(out,buf[si,f,q,k])
                checks+=out.size
print('Readout predictions matched:',checks)
