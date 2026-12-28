"""Check marginals by summing circular shifts; use a separate contrast matrix."""
import numpy as np
from pathlib import Path
import lzma,csv
pairs=np.frombuffer(lzma.decompress(Path('pairs.xz').read_bytes()),'<f8').reshape(4,6,2,2,4,32)
seeds=list(csv.DictReader(open('seeds.csv')))
H=(np.eye(4)-.25)@np.kron(np.eye(4),[[1,-1,-1,1]])
for i,s in enumerate(range(89030,89034)):
    b=lzma.decompress(Path(f'../bioF7Org8/{s}.xz').read_bytes())
    sign=np.frombuffer(b,'<i4',128,768)[2::4]
    bits=np.unpackbits(np.frombuffer(b,'u1',offset=1408),bitorder='little').reshape(32,17,46,5,32)
    full=np.concatenate([bits[:,[0]*16],bits[:,1:]],2)
    for j,arm in enumerate(['O','F','W','J','JF','JW']):
        x=np.roll(full[:,:,:,:2],3,axis=2).astype(np.int16)
        x[:,:,:3]=0
        d=1
        if 'J' in arm:
            x=sum(x[:,np.arange(16)//4*4+(np.arange(16)+k)%4] for k in range(4))
            d=4
        if arm[-1] in 'WF':
            a,b=(49,92) if arm[-1]=='W' else (78,82)
            temp=sum(np.roll(x[:,:,a:b],k,axis=2) for k in range(b-a))
            x*=b-a
            x[:,:,a:b]=temp
            d*=b-a
        gs=[];ds=[]
        for m in (0,1):
            t=full[...,np.arange(32)^m]
            joint=(x*t[:,:,:,2:3]).sum((1,2))
            u=x[:,:,78:82]
            intact=t[:,:,78:82,2,None]
            active=np.where(sign>0,t[:,:,78:82,3,None],t[:,:,78:82,4,None])
            response=((d-u)*intact+u*active).sum(2)/(4*d)
            h=np.einsum('ij,pjsk->pisk',H,response)
            for f in (0,1):
                train=np.arange(32)%8//4==f
                target=pairs[i,j,m,f]
                assert np.array_equal(target[2:],joint[train].sum(0))
                g=h[~train]
                v=sum((g[p]*g[q]).sum(0) for p in range(16) for q in range(16) if p!=q)/960
                assert np.allclose(v,target[:2],rtol=0,atol=1e-14)
                ds.extend(v[0]-v[1])
                vo=pairs[i,0,m,f]
                gs.extend(.5*np.sign(target[2]-target[3])*(vo[0]-vo[1]))
        row=seeds[6*i+j]
        assert abs(np.mean(ds)-float(row['D']))<1e-14 and abs(np.mean(gs)-float(row['G']))<1e-14
    print(s,'all 6 arms PASS')
