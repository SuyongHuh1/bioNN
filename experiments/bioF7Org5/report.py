import csv,sys,lzma
from pathlib import Path
import numpy as np
sys.path.insert(0,'../bioF7Org1')
from analyse import data,seeds,schedule,save,measures,fold
arms=['F','S21','M21','S29','M29']
raw=lzma.decompress(Path('raw.xz').read_bytes())
ref=np.frombuffer(lzma.decompress(Path('../bioF7L18N/pred.xz').read_bytes()),'u1').reshape(4,7,35,34,16)
offset=0
def take(dt,*shape):
    global offset
    v=np.frombuffer(raw,dt,int(np.prod(shape)),offset).reshape(shape)
    offset+=v.nbytes
    return v
rows=[];pred=[];means=[];dec=[]
p,j=np.indices((32,16))
def cross(x):
    # history is axis 0
    y=x.reshape(32,-1)
    gram=y@y.T
    v=(gram.sum()-gram.trace())/(32*31*y.shape[1])
    assert np.isclose(v,((y.sum(0)**2).mean()-(y*y).sum(0).mean())/(32*31))
    return v
for si,s in enumerate(seeds):
    X,y,seq=data(s);idx,hist=schedule(s,seq)
    wire=take('<i4',16,4,3)
    assert all(len(set(g[:,1]))==4 for g in wire)
    assert np.all(np.abs(wire[:,:,2])==1)
    rec=take('u1',5,32,16,64)
    t=rec[...,32:]
    spikes=np.unpackbits(rec[...,:32],axis=-1,bitorder='little').reshape(5,32,4,4,8,32).astype(float)
    local=[]
    for h in spikes:
        assert np.array_equal(h[:,:,:2,:4],h[:,:,np.arange(2)^1,:4])
        assert np.array_equal(h[:,:,2,:4],h[:,:,3,:4])
        A=h[:,:,:2]-h[:,:,2:]
        C=A[:,:,0,4:]-A[:,:,1,4:]
        local.append(dict(early=cross(A[:,:,:,:3]),R=cross(A[:,:,:,4:]),J=cross(C),power=(C*C).mean()))
    for f in range(2):
        assert np.array_equal(t[0]/8,X[:32,:,:32])
        x=np.ones((5,32,16,33));x[...,:32]=t/8
        scores=[]
        for target in [y[j],y[j^((p//2)%2)]]:
            W=np.zeros((5,33,8))
            for step,b in enumerate(seq):
                prev=hist[step,f+1];z=x[:,prev,b,None,:]
                W+=.05*z.transpose(0,2,1)*(target[prev,b]-z@W)/np.maximum(1,(z*z).sum(-1,keepdims=True)/8)
            v=(x.reshape(5,512,33)@W).reshape(5,32,16,8)
            top=np.argsort(-v,axis=-1,kind='stable')[...,:4]
            out=np.where(np.ptp(v,axis=-1)>0,(1<<top).sum(-1),0)
            if not scores:assert np.array_equal(out[0],ref[si,-1,f+1,:32])
            pred.append(out.astype('u1').tobytes())
            gap=np.where(target==1,v,np.inf).min(-1)-np.where(target==0,v,-np.inf).max(-1)
            scores.append((out==target@(1<<np.arange(8)),gap))
        for i,a in enumerate(arms):
            tr=fold[f];te=fold[1-f];good,gap=scores[0]
            rows.append(dict(seed=s,fold=f,arm=a,**local[i],
                seen=100*good[i,tr].mean(),novel=100*good[i,te].mean(),
                four=100*good[i,te].reshape(-1,4).all(1).mean(),margin=gap[i,te].mean(),
                history=100*scores[1][0][i,te].mean(),rate=t[i,te].mean()/8,**measures(x[i,:,:,:32],f)))
    g={}
    for a in arms:
        r=[v for v in rows if v['seed']==s and v['arm']==a]
        g[a]={k:np.mean([v[k] for v in r]) for k in list(r[0])[3:]}
        means.append(dict(seed=s,arm=a,**g[a]))
    F,S0,M0,S,M=g.values()
    I=M['J']-S['J']-M0['J']+S0['J']
    mech=[M['R']>F['R'],M['J']>max(0,S['J'],M0['J'],F['J']),I>0]
    rule=mech+[M['Cdot']>max(0,F['Cdot']),M['novel']-F['novel']>=6.25,
        M['novel']>S['novel'],M['novel']>M0['novel'],M['four']>0 and M['four']>=F['four'],
        M['history']>=F['history']-6.25]
    dec.append(dict(seed=s,interaction=I,gain=M['novel']-F['novel'],
        flags=''.join(str(int(v)) for v in rule),mechanism=int(all(mech)),passed=int(all(rule))))
assert offset==len(raw)
Path('output.xz').write_bytes(lzma.compress(b''.join(pred)))
for name,r in [('folds',rows),('seeds',means),('decision',dec)]:save(name,r)
print('arm',*list(means[0])[2:])
for a in arms:
    print(a,*[round(np.mean([r[k] for r in means if r['arm']==a]),7) for k in list(means[0])[2:]])
print(*dec[0])
for r in dec:print(*r.values())
