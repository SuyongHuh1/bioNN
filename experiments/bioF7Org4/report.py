import csv,sys,lzma
from pathlib import Path
import numpy as np
sys.path.insert(0,'../bioF7Org1')
from analyse import data,seeds,schedule,save,measures,fold
arms='FEHWGS'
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
for si,s in enumerate(seeds):
    X,y,seq=data(s);idx,hist=schedule(s,seq)
    for f in range(2):
        c=take('<i4',64,6)
        a,b,d=c[:,3:].T
        assert np.array_equal(d,np.sign(a)*(np.sign(a)==np.sign(b)))
        rec=take([('on','<i4'),('eff','<i4'),('x','u1',32)],6,32,16)
        first=take('u1',32,16,64)
        gates=take('u1',32,16,92,8)
        count=np.unpackbits(gates,axis=-1,bitorder='little').sum(2)
        on=rec['on'];t=rec['x']
        assert np.all(rec['eff']<=on) and np.all(on[0]==0)
        assert np.array_equal(on[1],np.minimum(3,92-first).sum(-1))
        assert np.array_equal(on[2],(92-first).sum(-1))
        assert np.all(on[3]==92*np.count_nonzero(d))
        assert np.array_equal(on[4],count.sum(-1)) and not count[...,d==0].any()
        assert np.array_equal(on[5],on[4,p^3,j^3])
        assert np.array_equal(t[0]/8,X[:32,:,:32])
        x=np.ones((6,32,16,33));x[...,:32]=t/8
        scores=[]
        for target in [y[j],y[j^((p//2)%2)]]:
            W=np.zeros((6,33,8))
            for step,b in enumerate(seq):
                prev=hist[step,f+1];z=x[:,prev,b,None,:]
                W+=.05*z.transpose(0,2,1)*(target[prev,b]-z@W)/np.maximum(1,(z*z).sum(-1,keepdims=True)/8)
            v=(x.reshape(6,512,33)@W).reshape(6,32,16,8)
            top=np.argsort(-v,axis=-1,kind='stable')[...,:4]
            out=np.where(np.ptp(v,axis=-1)>0,(1<<top).sum(-1),0)
            if not scores:assert np.array_equal(out[0],ref[si,-1,f+1,:32])
            pred.append(out.astype('u1').tobytes())
            gap=np.where(target==1,v,np.inf).min(-1)-np.where(target==0,v,-np.inf).max(-1)
            scores.append((out==target@(1<<np.arange(8)),gap))
        for i,a in enumerate(arms):
            tr=fold[f];te=fold[1-f];good,gap=scores[0]
            rows.append(dict(seed=s,fold=f,arm=a,selected=np.count_nonzero(d),on=on[i,te].mean(),
                effective=rec['eff'][i,te].mean(),changed=(t[i,te]!=t[0,te]).sum(-1).mean(),
                seen=100*good[i,tr].mean(),novel=100*good[i,te].mean(),
                four=100*good[i,te].reshape(-1,4).all(1).mean(),margin=gap[i,te].mean(),
                history=100*scores[1][0][i,te].mean(),rate=t[i,te].mean()/8,**measures(x[i,:,:,:32],f)))
    g={}
    for a in arms:
        r=[v for v in rows if v['seed']==s and v['arm']==a]
        g[a]={k:np.mean([v[k] for v in r]) for k in list(r[0])[3:]}
        means.append(dict(seed=s,arm=a,**g[a]))
    F,E,H,W,G,S=g.values()
    n=G['novel']
    rule=[n-F['novel']>=6.25,n>W['novel'],n>S['novel'],G['Cdot']>F['Cdot'],
          G['four']>=F['four'],G['four']>0,G['history']>=F['history']-6.25]
    dec.append(dict(seed=s,GF=n-F['novel'],GW=n-W['novel'],GS=n-S['novel'],
        flags=''.join(str(int(v)) for v in rule),passed=int(all(rule)),E=E['changed'],H=H['changed'],
        short=int(H['changed']>0 and E['changed']<=.9*H['changed'])))
assert offset==len(raw)
Path('output.xz').write_bytes(lzma.compress(b''.join(pred)))
for name,r in [('folds',rows),('seeds',means),('decision',dec)]:save(name,r)
print('arm',*list(means[0])[2:])
for a in arms:
    print(a,*[round(np.mean([r[k] for r in means if r['arm']==a]),7) for k in list(means[0])[2:]])
print(*dec[0])
for r in dec:print(*r.values())
