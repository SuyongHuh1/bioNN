"""Independent sequential replay and post-hoc equal-repetition comparison."""
import csv,numpy as np,lzma
from pathlib import Path
def load(n,dt,shape):
    return np.frombuffer(lzma.decompress(Path(n+'.xz').read_bytes()),dt).reshape(shape)
order=load('order','u1',(4,4096,2))
pred=load('pred','u1',(4,7,35,34,16))
weights=load('weights','<f8',(4,35,33,8))
seen=[];maxerr=0
for si,s in enumerate(range(89030,89034)):
    buf=lzma.decompress(Path('../bioF7L18M',str(s)+'.xz').read_bytes())
    ids=np.frombuffer(buf,'<u2',32,512)
    spikes=np.frombuffer(buf,'u1',offset=576).reshape(576,46,64)
    x=np.ones((34,16,33))
    for i,b in enumerate(ids):
        time=((spikes[:,-8:,b//8]>>(b%8))&1).sum(1)/8
        x[:,:,i]=np.r_[time[:528],time[544::2]].reshape(34,16)
    y=np.empty((16,8))
    for tag,k,h,*v in csv.reader(open('../bioF7L18L/features.csv')):
        if int(k)!=s or h!='0':continue
        if tag=='order':assert bytes(order[si,:,0])==bytes.fromhex(v[0])
        elif int(v[0])<16:y[int(v[0])]=list(v[1])
    target=y@(2**np.arange(8))
    seq,idx=order[si].T
    for j in range(16):assert np.all(np.sort(idx[seq==j].reshape(16,16))==np.arange(16))
    for a in range(35):
        w=np.zeros((33,8))
        if a==0:hist=[32]*4096
        elif a<3:hist=idx//4*8+4*(a-1)+idx%4
        else:hist=[a-3]*4096
        def classify(z):
            r=z@w
            top=np.argsort(-r,axis=-1,kind='stable')[...,:4]
            return np.where(np.ptp(r,axis=-1)>0,(1<<top).sum(-1),0)
        for t in range(4097):
            if t in (0,128,512,1024,2048,3072,4096):
                n=[0,128,512,1024,2048,3072,4096].index(t)
                assert np.array_equal(classify(x),pred[si,n,a])
            if a>=3 and t in (256,4096):
                p=a-3
                assert np.all(np.bincount(seq[:t])==t//16)
                same=np.mean(classify(x[p])==target)*100
                other=1+p//4%2
                mixed=np.mean(pred[si,-1,other,p]==target)*100
                seen.append([s,p,t,same,mixed,same-mixed])
            if t==4096:break
            j=seq[t];b=x[hist[t],j]
            w+=.05*np.outer(b,y[j]-b@w)/max(1,b@b/8)
        maxerr=max(maxerr,np.max(abs(w-weights[si,a])))
assert maxerr<1e-12
with open('repetitions.csv','w') as f:
    c=csv.writer(f,lineterminator='\n')
    c.writerow(['seed','p','S_step','S_own','M_seen4096','diff']);c.writerows(seen)
print('checked',pred.size,'predictions, maximum weight error',maxerr)
for s in range(89030,89034):
    print(s,'S256 M4096 diff',np.mean([r[3:] for r in seen if r[0]==s and r[2]==256],axis=0))
print('overall',np.mean([r[3:] for r in seen if r[2]==256],axis=0))
