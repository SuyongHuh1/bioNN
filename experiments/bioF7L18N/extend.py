"""Repeat the original sequence. Check each pass with its composed affine map."""
from learn import *
order=load('order',(4,4096,2),'u1')
weights=load('weights',(4,35,33,8),'<f8')
rows=[];trace=[];res=0
for si,s in enumerate(seeds):
    X,Y,seq=data(s)
    idx,h=schedule(s,seq)
    assert np.array_equal(order[si,:,1],idx)
    W=weights[si,1:3].copy()
    def learn(w):
        for j,p in zip(seq,h[:,1:3]):
            x=X[p,j,None,:]
            w+=.05*x.transpose(0,2,1)*(Y[j]-x@w)/np.maximum(1,(x*x).sum(-1,keepdims=True)/8)
    A=np.stack([np.eye(33)]*2)
    for j,p in zip(seq,h[:,1:3]):
        for f in range(2):
            b=X[p[f],j]
            A[f]=(np.eye(33)-.05*np.outer(b,b)/max(1,b@b/8))@A[f]
    alt=np.zeros_like(W)
    base=evaluate(X,Y,weights[si])[1]
    for k in range(1,17):
        if k>1:learn(W)
        alt=A@alt+weights[si,1:3]
        res=max(res,np.max(abs(alt-W)))
        out,ok,_=evaluate(X,Y,W)
        assert np.array_equal(out,evaluate(X,Y,alt)[0])
        trace.append(out)
        good=ok[np.arange(2)[:,None],fold]
        new=ok[np.arange(2)[:,None],fold[::-1]]
        a=100*good.mean();b=100*new.mean()
        gap=100*base[np.arange(32)+3,np.arange(32)].mean()-a
        gain=b-100*base[0,:32].mean()
        rows.append(dict(seed=s,passes=k,seen=a,novel=b,Sgap=gap,gain=gain,
            close=int(gap<=6.25),large=int(gap>=12.5),partial=int(gain>=6.25 and a-b<=6.25)))
assert res<1e-10
pack('extended',trace,'u1')
with open('extended.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
print('affine replay max error',res)
for k in range(1,17):
    rr=[r for r in rows if r['passes']==k]
    print(k,*[np.mean([r[q] for r in rr]) for q in ('seen','novel','Sgap')],*[sum(r[q] for r in rr) for q in ('close','large','partial')])
