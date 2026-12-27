"""Frozen hidden network. Only the current training row enters the update."""
import numpy as np, csv, base64, zlib
from pathlib import Path
import itertools as it
arms=['R','N','C','CN','F']
bits=1<<np.arange(32,dtype=np.int64)
def score(v,y):
    idx=np.argsort(-v,axis=-1,kind='stable')[...,:4]
    hit=np.take_along_axis(np.broadcast_to(y,v.shape),idx,-1).all(-1)
    return (hit & (v.max(-1)!=v.min(-1)))@bits[:v.shape[1]]
def save(name,rows):
    with open(name+'.csv','w') as f:
        c=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        c.writeheader();c.writerows(rows)
def pc(n):return int(n).bit_count()*6.25
def frac(q,d):return 100*int(q).bit_count()/int(d).bit_count() if d else None
raw=zlib.decompress(base64.b64decode(Path('../bioF7L18K/raw.zlib.b64').read_bytes()))
refs={};targets={};hashes={}
for row in csv.reader(raw.decode().splitlines()):
    tag,s,a,p,c,m,h,t,*r=row
    if a!='R' or m!='AB':continue
    key=int(s),int(h),int(t)
    if tag=='eval' and r[0] in ('reset','stream'):refs[key+(r[0],)]=int(r[1],16)
    if tag=='stim':targets[int(s),int(r[0])]=r[2]
    if tag=='cost':hashes[key]=int(r[-1])
checked={};summary=[];curve=[];traces=[]
for seed,rows in it.groupby(csv.reader(open('features.csv')),lambda r:int(r[1])):
    X=np.zeros((2,32,33));Y=np.zeros((32,8));order={}
    for kind,_,h,*v in rows:
        h=int(h)
        if kind=='order':
            order[h]=bytes.fromhex(v[0])
            assert len(order[h])==4096
            assert np.all(np.sort(np.frombuffer(order[h],dtype='u1').reshape(-1,16),axis=1)==np.arange(16)+16*h)
        else:
            j=int(v[0]);assert v[1]==targets[seed,j]
            X[h,j,:32]=np.array(list(v[2]),float)/8
            Y[j]=list(v[1])
    mu=np.zeros((5,1,33));mu[[0,2],0,32]=-1
    W=np.zeros((5,33,8))
    def measure(h=0):return score((X[h]-mu)@W,Y)
    total=np.zeros((5,3));res=np.zeros(5);first=[None]*5
    for ph in range(2):
        digest=0
        ema=np.array([0,0,1,1,1-ph])[:,None,None]/256
        if ph:
            start=measure()&65535;survive=start.copy()
            trace=np.empty((4097,5),dtype='<u2')
        for t,j in enumerate([None,*order[ph]]):
            if t:
                digest=(digest*65537+j)%(1<<64)
                b=X[0,j]-mu
                delta=.05*b.transpose(0,2,1)*(Y[j]-b@W)/np.maximum(1,(b*b).sum(-1,keepdims=True)/8)
                dm=ema*b;dm[:,:,32]=0
                if ph:
                    A=X[0,:16]-mu;old=A@W
                    cross=A@b.transpose(0,2,1)
                    step=.05*cross*(Y[j]-b@W)/np.maximum(1,(b*b).sum(-1,keepdims=True)/8)
                W+=delta;mu+=dm
                if ph:
                    drift=-dm@W
                    now=(X[0,:16]-mu)@W
                    res=np.maximum(res,abs(now-old-step-drift).max((1,2)))
                    total+=np.stack([abs(cross).mean((1,2)),(step**2).mean((1,2)),(drift**2).mean((1,2))],1)
            if ph:
                trace[t]=score(now,Y[:16]) if t else start
                survive &= trace[t]
            if t%16:continue
            masks=measure()
            if ph:assert np.all(trace[t]==(masks&65535))
            if (seed,ph,t) in hashes:assert hashes[seed,ph,t]==digest
            for method in ['reset','stream'] if t==4096 else ['reset']:
                key=seed,ph,t,method
                if key in refs:
                    checked[key]=int((masks if method=='reset' else measure(1))[0])
                    assert checked[key]==refs[key],(key,checked[key],refs[key])
            curve.append([seed,ph,t,*[f'{m:08x}' for m in masks]])
            if ph:
                for i,m in enumerate(masks):
                    if first[i] is None and pc(m>>16)>=37.5:
                        first[i]=(t,frac(m&start[i],start[i]),pc(m>>16))
        if not ph:stream0=measure(1)
    assert max(res)<1e-11 and np.isfinite(W).all() and np.array_equal(mu[:,0,32],[-1,0,-1,0,0])
    traces.append(trace.tobytes())
    for i,a in enumerate(arms):
        d=start[i];m=masks[i];u=measure(1)[i]
        hit,held,bacc=first[i] or (None,None,None)
        z=total[i]/4096
        summary.append(dict(seed=seed,arm=a,A0=pc(d),A1=pc(m&65535),B=pc(m>>16),
            retained=frac(m&d,d),everLost=frac(d&~survive[i],d),overlap=z[0],
            writeRMS=z[1]**.5,driftRMS=z[2]**.5,residual=res[i],
            first=hit,held=held,BatFirst=bacc,stream0=pc(stream0[i]&65535),
            streamA=pc(u&65535),streamB=pc(u>>16)))
assert checked==refs and len(checked)==64
save('seeds',summary)
with open('masks.csv','w') as f:
    c=csv.writer(f,lineterminator='\n');c.writerow(['seed','phase','step',*arms]);c.writerows(curve)
import textwrap
Path('trace.b64').write_text('\n'.join(textwrap.wrap(base64.b64encode(zlib.compress(b''.join(traces),9)).decode(),96))+'\n')
print('L18K matches',len(checked),'max residual',max(r['residual'] for r in summary))
