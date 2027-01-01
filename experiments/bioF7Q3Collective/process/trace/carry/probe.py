import numpy as np,csv,itertools,functools
from scipy.optimize import linprog
records=np.fromfile('state.bin',dtype=[('s','<i4'),('k','<i4'),('g','<i4',4),('u','<f4',(4,48)),('out','u1',(2,256))])
assert len(records)==2000
old={(s,k):mask for s,k,m,mask,*_ in (map(int,r) for r in csv.reader(open('../abstractA/check.csv'))) if not m}
E=np.eye(4)
def digits(v):return (v[:,None]>>np.arange(0,8,2))&3
X=digits(np.arange(256))
Y=digits(2*np.arange(256))
test=np.array([a<<j for a in [9,11,13,15] for j in range(3)])
train=[np.array([a<<j for a in [2,3,5,7] for j in range(3)]),np.setdiff1d(np.arange(128),np.r_[test,[72,88,104,120]])]
def features(u):
 z=np.zeros_like(u)
 for j in range(1,4):z[:,j]=u[:,j-1]+.5*z[:,j-1]
 return z
def fit(x,y,t):
 a=x.mean(0);b=y.mean(0);v=x-a
 return (t-a)@np.linalg.solve(v.T@v+.001*np.eye(x.shape[1]),v.T@(y-b))+b
@functools.lru_cache(None)
def feasible(g):
 # In the basis of the four u rows any readout has four scores per class plus intercept.
 # Require correct minus competing score >= t. Maximize t up to 1.
 u=E[X[:128]];mix=(u+features(u)).reshape(-1,4)
 f=np.c_[mix,np.ones(len(mix))];base=E[np.array(g)[X[:128].ravel()]]
 y=Y[:128].ravel();i,v=np.where(E[y]==0)
 delta=E[v]-E[y[i]]
 A=np.c_[(delta[:,:,None]*f[i,None,:]).reshape(len(i),20),np.ones(len(i))]
 b=base[i,y[i]]-base[i,v]
 r=linprog(np.r_[np.zeros(20),-1],A_ub=A,b_ub=b,bounds=[(None,None)]*20+[(None,1)],method='highs')
 assert r.success and (A@r.x-b).max()<1e-6
 return int(r.x[-1]>1e-7)
def evaluate(rec):
 s,k,g,basis,out=rec;tr=train[k//3];u=basis[X];z=features(u)
 orig,off=map(digits,out)
 if s<=26000:
    assert sum(int(out[0,n]==2*n)<<i for i,n in enumerate(test))==old[s,k]
 w=np.linalg.lstsq(basis.astype(float),[-1,-1,1,1],rcond=None)[0]
 err=max(abs(basis@w-[-1,-1,1,1]))
 signed=(z[:64,3]@w)*np.where(X[:64,2]>=2,1,-1)
 margin=signed.min()
 valid=int(err<1e-6 and margin>0)
 row=[s,k,''.join(map(str,g)),int(np.linalg.matrix_rank(basis.astype(float))),valid,feasible(tuple(g))]
 def tail(x,idx):return x[idx,1:].reshape(-1,x.shape[-1])
 carry=Y[:,:,None]%2
 target=tail(carry,test).ravel()
 def binary(pred):
    pred=np.asarray(pred).ravel()
    return [int(pred[target==1].sum()),int((1-pred[target==0]).sum()),int(pred[1])]
 row+=binary(orig[test,1:]%2)
 for x in (z,u):
    y=fit(tail(x,tr),2*tail(carry,tr)-1,tail(x,test)).ravel()>0
    row+=binary(y)
    if x is z:row+=binary(np.random.default_rng(s).permutation(y))
 def score(p):
    y=(p@np.array([1,4,16,64]))
    a=test[::3];b=a.copy();ok=np.ones(4,bool)
    for j in range(1,4):
        b=y[b];ok&=b==(a<<j)
    return [int((p[test]==Y[test]).sum()),int((y[test]==test*2).sum()),int(ok.sum()),int(ok[0])]
 row+=score(orig)+score(off)
 base=E[g[X]]
 for x,b in [(u+z,base),(np.concatenate([u,z],axis=2),base),(u,base)]:
    pred=fit(x[tr].reshape(-1,x.shape[-1]),(E[Y]-b)[tr].reshape(-1,4),x)
    row+=score((pred+b).argmax(2))
    if x.shape[-1]==96:full=int(np.all((pred+b).argmax(2)[:128]==Y[:128],axis=1).sum())
 row.append(full)
 return row
print('positive',sum((Y[test,1:]%2).ravel()))
with open('raw.csv','w') as f:
 writer=csv.writer(f,lineterminator='\n')
 for rec in records:writer.writerow(evaluate(rec))
print(feasible.cache_info())
