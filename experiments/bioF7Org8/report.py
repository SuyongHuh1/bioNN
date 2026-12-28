import csv,lzma,sys
import numpy as np
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,'../bioF7L18N')
from learn import fold,seeds
def save(n,rows):
    with open(n+'.csv','w') as out:
        w=csv.DictWriter(out,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)
def phi2(a,b,c,n):
    den=a*(n-a)*b*(n-b)
    return Fraction((n*c-a*b)**2,den) if den else Fraction(0)
def value(z):
    r=z[:,:,78:82].mean(2).reshape(16,4,4,32)
    h=r[:,:,0]-r[:,:,1]-r[:,:,2]+r[:,:,3]
    h-=h.mean(1,keepdims=True)
    gram=np.einsum('pck,qck->pqk',h,h)
    v=gram[~np.eye(16,dtype=bool)].mean(0)/4
    assert np.allclose(v,((h.sum(0)**2).sum(0)-(h*h).sum((0,1)))/(16*15*4))
    return v
pairs=[];summary=[];dec=[];observ=[]
for s in seeds:
    buf=lzma.decompress(Path(f'{s}.xz').read_bytes())
    old=lzma.decompress(Path(f'../bioF7Org7/{s}.xz').read_bytes())
    assert buf[:1408]==old[:1408]
    sign=np.frombuffer(buf,'<i4',128,768).reshape(32,4)[:,2]
    raw=np.unpackbits(np.frombuffer(buf,'u1',offset=1408).reshape(32,17,46,5,4),axis=-1,bitorder='little')
    prev=np.broadcast_to(raw[:,:1],raw[:,1:].shape)
    data=np.concatenate([prev,raw[:,1:]],2)
    ref=np.unpackbits(np.frombuffer(old,'u1',512*64,1408).reshape(32,16,64)[:,:,:32],axis=-1,bitorder='little').reshape(32,16,8,32)
    assert np.array_equal(ref[:,:,:4],data[:,:,75:79,0])
    assert np.array_equal(ref[:,:,4:],data[:,:,78:82,2])
    assert (data[:,:,:,3]>=data[:,:,:,2]).all() and (data[:,:,:,4]<=data[:,:,:,2]).all()
    arrivals=np.zeros_like(data[:,:,:,:2])
    arrivals[:,:,3:]=data[:,:,:-3,:2]
    for mirror in range(2):
        ix=np.arange(32)^mirror
        y=data[:,:,:,2][...,ix]
        changed=np.where(sign>0,data[:,:,:,3][...,ix],data[:,:,:,4][...,ix])
        for f in range(2):
            tr,te=fold[f],fold[1-f]
            scores=[];vals=[]
            for source in range(2):
                x=arrivals[:,:,:,source]
                on=np.where(x,changed,y)
                vals.append(value(on[te]))
                train=np.stack([x[tr],y[tr],x[tr]*y[tr],on[tr],x[tr]*on[tr],y[tr]!=on[tr]])
                counts=train.sum(axis=(1,2,3))
                n=train[0].size//32
                row=[]
                for k,col in enumerate(counts.T):
                    a,b,c,d,e,m=map(int,col)
                    K=n*c-a*b
                    row.append(dict(phi=phi2(a,b,c,n),rate=a,coinc=c,cov=K,absCov=abs(K),flip=m,active=phi2(a,d,e,n)))
                    observ.append(dict(seed=s,mirror=mirror,fold=f,k=k,source='LB'[source],sign=sign[k],N=n,a=a,b=b,c=c,on=d,joint=e,flips=m,V=vals[-1][k]))
                scores.append(row)
            for k in range(32):
                z=dict(seed=s,mirror=mirror,fold=f,k=k,sign=sign[k],L=vals[0][k],B=vals[1][k])
                for name,u in scores[0][k].items():
                    v=scores[1][k][name]
                    z[name]=1. if u>v else 0. if u<v else .5
                pairs.append(z)
    group=pairs[-128:]
    dv=np.array([r['L']-r['B'] for r in group])
    p={};g={}
    for name in scores[0][0]:
        pick=np.array([r[name] for r in group])
        p[name]=pick.mean();g[name]=((pick-.5)*dv).mean()
        summary.append(dict(seed=s,score=name,p=p[name],ties=(pick==.5).mean(),G=g[name]))
    a=p['phi']>=.60 and p['phi']>max(p['rate'],p['coinc'])
    b=g['phi']>max(0,g['rate'],g['coinc'],g['flip'])
    dec.append(dict(seed=s,p=p['phi'],gain=g['phi'],LminusB=dv.mean(),identity=int(a),utility=int(b),passed=int(a and b)))
for name,rows in [('pairs',pairs),('seeds',summary),('decision',dec)]:save(name,rows)
Path('counts.xz').write_bytes(lzma.compress((','.join(observ[0])+'\n'+''.join(','.join(map(str,r.values()))+'\n' for r in observ)).encode()))
print('score p ties G')
for name in scores[0][0]:
    print(name,*[np.mean([v[k] for v in summary if v['score']==name]) for k in ['p','ties','G']])
for key in 'LB':print(key,np.mean([r[key] for r in pairs]))
print(*dec[0])
for r in dec:print(*r.values())
