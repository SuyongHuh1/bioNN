import numpy as np
import csv,lzma
from pathlib import Path
base=Path('../bioF7Org8')
arms=['O','F','W','J','JF','JW']
fold=np.array([np.flatnonzero((np.arange(32)//4)%2==f) for f in (0,1)])
def save(n,r):
    with open(n+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=r[0],lineterminator='\n')
        w.writeheader();w.writerows(r)
def expected(x,arm):
    # [history, context, item, tick, source, pair]. Exact integer numerator.
    a=x.astype(np.int16)
    d=1
    if 'J' in arm:
        a[:]=a.sum(2,keepdims=True)
        d*=4
    if arm[-1] in 'FW':
        t=slice(78,82) if arm[-1]=='F' else slice(49,92)
        k=t.stop-t.start
        v=a[:,:,:,t].sum(3,keepdims=True)
        a*=k
        a[:,:,:,t]=v
        d*=k
    assert np.array_equal(a.sum((2,3)),d*x.sum((2,3)))
    if 'J' not in arm:assert np.array_equal(a.sum(3),d*x.sum(3))
    if arm=='J':assert np.array_equal(a.sum(2),d*x.sum(2))
    if arm=='F':assert np.array_equal(a[:,:,:,78:82].sum(3),d*x[:,:,:,78:82].sum(3))
    return a,d
def value(z):
    u=z.mean(3)
    h=u[:,:,0]-u[:,:,1]-u[:,:,2]+u[:,:,3]
    h-=h.mean(1,keepdims=True)
    v=((h.sum(0)**2).sum(0)-(h*h).sum((0,1)))/(16*15*4)
    assert np.allclose(v,np.mean([np.mean(h[p]*h[q],0) for p in range(16) for q in range(p)],0))
    return v
def pick(v):
    return .5+.5*np.sign(v[0]-v[1])
def main():
    records=[];dec=[];allpairs=[];raw=[]
    prev=list(csv.DictReader(open(base/'pairs.csv')))
    for s in range(89030,89034):
        path=base/f'{s}.xz'
        buf=lzma.decompress(path.read_bytes())
        sign=np.frombuffer(buf,'<i4',128,768).reshape(32,4)[:,2]
        bits=np.unpackbits(np.frombuffer(buf,'u1',offset=1408).reshape(32,17,46,5,4),axis=-1,bitorder='little')
        data=np.concatenate([np.broadcast_to(bits[:,:1],bits[:,1:].shape),bits[:,1:]],2).reshape(32,4,4,92,5,32)
        x=np.zeros_like(data[...,:2,:])
        x[:,:,:,3:]=data[:,:,:,:-3,:2]
        rate=[pick(x[f].sum((0,1,2,3),dtype=np.int64)) for f in fold]
        for arm in arms:
            a,d=expected(x,arm)
            for m in (0,1):
                ix=np.arange(32)^m
                y=data[...,2:3,:][...,ix].astype(np.int16)
                b=data[:,:,:,78:82]
                active=np.where(sign>0,b[...,3:4,:][...,ix],b[...,4:5,:][...,ix])
                y0=y[:,:,:,78:82]
                z=y0+(a[:,:,:,78:82]/d)*(active-y0)
                for f in (0,1):
                    c=(a[fold[f]]*y[fold[f]]).sum((0,1,2,3))
                    v=value(z[fold[1-f]])
                    p=pick(c)
                    key=(m*2+f)*32
                    if arm=='O':
                        old=prev[(s-89030)*128+key:(s-89030)*128+key+32]
                        for values,name in zip([v[0],v[1],p,rate[f]],['L','B','coinc','rate']):
                            assert np.allclose(values,[float(r[name]) for r in old],atol=1e-15,rtol=0)
                    raw.append(np.stack([*v,*c],0))
                    for k in range(32):
                        allpairs.append([s,arm,m,f,k,v[0,k],v[1,k],p[k],rate[f][k]])
        r=np.array(allpairs[-6*128:],dtype=object)[:,5:].astype(float).reshape(6,128,4)
        diff=r[:,:,0]-r[:,:,1]
        D=diff.mean(1)
        G=((r[:,:,2]-.5)*diff[0]).mean(1)
        gr=((r[0,:,3]-.5)*diff[0]).mean()
        for i,arm in enumerate(arms):
            records.append(dict(seed=s,arm=arm,L=r[i,:,0].mean(),B=r[i,:,1].mean(),D=D[i],
                retained=D[i]/D[0],pickL=r[i,:,2].mean(),G=G[i],rateG=gr))
        dec.append(dict(seed=s,F=int(D[0]>0 and D[1]<=D[0]/2),W=int(D[0]>0 and D[2]<=D[0]/2),
             J=int(D[0]>0 and D[3]<=D[0]/2),coinc=int(G[0]>max(gr,*G[1:4])),
             IF=D[0]-D[1]-D[3]+D[4],IW=D[0]-D[2]-D[3]+D[5]))
    Path('pairs.xz').write_bytes(lzma.compress(np.array(raw,dtype='<f8').tobytes()))
    save('seeds',records);save('decision',dec)
    print(*list(records[0])[1:])
    for arm in arms:
        print(arm,*[round(np.mean([r[k] for r in records if r['arm']==arm]),9) for k in list(records[0])[2:]])
    print(*dec[0])
    for r in dec:print(*r.values())
if __name__=='__main__':main()
