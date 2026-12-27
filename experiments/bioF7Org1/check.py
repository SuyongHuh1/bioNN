from analyse import *
times=np.frombuffer(lzma.decompress(Path('timing.xz').read_bytes()),'u1').reshape(4,2,2,3,32,2,8,4)
out=np.frombuffer(lzma.decompress(Path('output.xz').read_bytes()),'u1').reshape(4,2,2,6,32,16)
raw=unpack()
tim=[];n=0
for si,s in enumerate(seeds):
    X,y,seq=data(s)
    idx,h=schedule(s,seq)
    for f in range(2):
        for l in range(2):
            c,rd,tr=next(raw)
            wire=c[:,4:36].reshape(512,8,4)
            for i,E in enumerate(wire):
                src,before,after,v=E.T
                ids=list(np.where(c[src,1]>0)[0])
                ref=before.copy()
                if l and len(ids)>=2 and c[i,0]<0:
                    a=min(ids,key=lambda k:c[src[k],3]);u=min(ids,key=lambda k:ref[k])
                    ref[a],ref[u]=ref[u],ref[a]
                    ids.remove(a)
                    back=[k for k in ids if i in wire[src[k],:,0]]
                    b=back[0] if back else max(ids,key=lambda k:c[src[k],3])
                    u=max(ids,key=lambda k:ref[k]);ref[b],ref[u]=ref[u],ref[b]
                assert np.array_equal(ref,after)
            for mode in range(3):
                arm=str(l)+'0LS'[mode]
                r=tr[mode,:,:,:32]
                z=np.concatenate((r.astype(float)/8,np.ones((32,16,1))),axis=2)
                for task in range(2):
                    w=np.zeros((33,8))
                    for j,p in zip(seq,h[:,f+1]):
                        b=z[p,j]
                        w+=.05*np.outer(b,y[j^(task*((p>>1)&1))]-b@w)/max(1,b@b/8)
                    v=z@w
                    pr=np.where(np.ptp(v,axis=2)>0,(2**np.argsort(-v,kind='stable',axis=2)[:,:,:4]).sum(-1),0)
                    assert np.array_equal(pr,out[si,f,task,3*l+mode])
                    n+=pr.size
                for axis,bit in enumerate([2,1]):
                    t=times[si,f,l,mode,:,axis].astype(int)
                    first,last,d,hi=t.transpose(2,0,1)
                    d=d+256*hi
                    assert np.all((last>=38)==(d>0))
                    i=np.flatnonzero((np.arange(16)&bit)==0)
                    assert np.all((r[:,i].astype(int)-r[:,i^bit]).__abs__().sum(2)<=d)
                    q=fold[1-f];a=first[q];start=28 if axis else 0
                    tim.append(dict(seed=s,fold=f,arm=arm,axis=['first','last'][axis],
                        hit=100*(a<46).mean(),lagCapped=(a-start).mean(),early=100*(a<38).mean(),
                        raster=100*(d[q]>0).mean(),hamming=d[q].mean()/256))
save('arrival',tim)
print('Independent readout predictions matched',n)
for axis in ['first','last']:
    print(axis,'hit lagCapped early raster hamming')
    for a in ['00','0L','0S','10','1L','1S']:
        print(a,*[round(np.mean([r[k] for r in tim if r['arm']==a and r['axis']==axis]),5) for k in list(tim[0])[4:]])
