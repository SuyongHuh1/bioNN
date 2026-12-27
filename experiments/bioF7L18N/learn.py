"""Replay the fixed circuit traces. Only the readout learns."""
import numpy as np
from pathlib import Path
import csv,lzma
M=Path('../bioF7L18M')
L=Path('../bioF7L18L')
steps=[0,128,512,1024,2048,3072,4096]
seeds=range(89030,89034)
fold=np.array([np.flatnonzero((np.arange(32)//4)%2==f) for f in range(2)])
def data(s):
    raw=lzma.decompress((M/f'{s}.xz').read_bytes())
    rd=np.frombuffer(raw,'<u2',32,512)
    spikes=np.unpackbits(np.frombuffer(raw,'u1',offset=576),bitorder='little').reshape(576,46,512)
    features=spikes[:,-8:,rd].mean(1)
    X=np.ones((34,16,33))
    X[:32,:,:32]=features[:512].reshape(32,16,32)
    X[32,:,:32]=features[512:528]
    X[33,:,:32]=features[544::2]
    y=np.zeros((16,8))
    for typ,k,h,*v in csv.reader(open(L/'features.csv')):
        if int(k)!=s:continue
        if typ=='order':
            if h=='0':seq=np.frombuffer(bytes.fromhex(v[0]),dtype='u1')
        elif int(v[0])<16:
            j=int(v[0]);y[j]=list(v[1])
            assert np.array_equal(np.array(list(v[2]),float)/8,X[32+int(h),j,:32])
    assert np.all(y.sum(1)==4) and np.all(np.sort(seq.reshape(-1,16))==np.arange(16))
    return X,y,seq
def schedule(s,seq):
    rng=np.random.default_rng(s+18000000)
    idx=np.zeros(4096,dtype=int)
    for j in range(16):
        idx[seq==j]=np.concatenate([rng.permutation(16) for _ in range(16)])
    hist=np.empty((4096,35),dtype=int)
    hist[:,0]=32;hist[:,1:3]=fold[:,idx].T;hist[:,3:]=np.arange(32)
    for f in range(2):
        count=np.zeros((32,16),int)
        np.add.at(count,(hist[:,f+1],seq),1)
        assert np.all(count[fold[f]]==16) and not count[fold[1-f]].any()
    return idx,hist
def evaluate(X,Y,W):
    scores=(X.reshape(-1,33)@W).reshape(len(W),34,16,8)
    top=np.argsort(-scores,axis=-1,kind='stable')[...,:4]
    on=np.zeros_like(scores,dtype=bool)
    np.put_along_axis(on,top,True,axis=-1)
    on[np.ptp(scores,axis=-1)==0]=False
    pos=Y.astype(bool)
    margin=np.where(pos,scores,np.inf).min(-1)-np.where(pos,-np.inf,scores).max(-1)
    ok=(on==pos).all(-1)
    assert np.all(ok[margin!=0]==(margin[margin!=0]>0))
    return on@(1<<np.arange(8)),ok,margin
def pack(name,a,dtype):
    Path(name+'.xz').write_bytes(lzma.compress(np.array(a,dtype=dtype).tobytes()))
def load(name,shape,dtype):
    return np.frombuffer(lzma.decompress(Path(name+'.xz').read_bytes()),dtype=dtype).reshape(shape)
def train():
    weights=[];pred=[];order=[]
    for s in seeds:
        X,y,seq=data(s)
        idx,hist=schedule(s,seq)
        order.append(np.stack([seq,idx],axis=1))
        w=np.zeros((35,33,8))
        for t in range(4097):
            if t in steps:pred.append(evaluate(X,y,w)[0])
            if t==4096:break
            j=seq[t]
            x=X[hist[t],j,None,:]
            err=y[j]-x@w
            w+=.05*x.transpose(0,2,1)*err/np.maximum(1,(x*x).sum(-1,keepdims=True)/8)
        weights.append(w)
    pack('weights',weights,'<f8');pack('pred',pred,'u1');pack('order',order,'u1')
if __name__=='__main__':train()
