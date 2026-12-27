"""Exact witnesses for the L18N ranking problem. No fitted parameters are reused."""
import sys, csv, json, lzma, math
import numpy as np
from scipy.optimize import linprog
from sympy import Matrix
sys.path.insert(0,'../bioF7L18N')
from learn import data,fold,seeds
from itertools import combinations

def dual(C):
    # Extreme point of {lambda >= 0: C.T lambda=0, sum lambda=1}.
    if not len(C):return
    B=np.vstack([C.T,np.ones(len(C))])
    r=linprog(np.zeros(len(C)),A_eq=B,b_eq=np.r_[np.zeros(C.shape[1]),1],method='highs-ds')
    if not r.success:return
    for eps in (1e-9,0):
        ids=np.flatnonzero(r.x>eps)
        N=Matrix(C[ids].T.tolist()).to_DM().nullspace()
        if N.shape[0]!=1:continue
        v=list(map(int,N.to_list()[0]))
        if max(v)<=0:v=[-q for q in v]
        if min(v)<0 or not max(v):continue
        g=math.gcd(*v)
        return [(int(i),q//g) for i,q in zip(ids,v) if q]

def pair(Z,Y,remaining):
    for a,b in combinations(range(8),2):
        ids=[i for i in remaining if Y[i,a]!=Y[i,b]]
        sign=Y[ids,a]-Y[ids,b]
        if not len(ids) or abs(sum(sign))==len(ids):continue
        ans=dual(Z[ids]*sign[:,None])
        if ans:return [[ids[k],a if sign[k]>0 else b,b if sign[k]>0 else a,q] for k,q in ans]

def full(Z,Y):
    ijk=np.argwhere(Y[:,:,None]>Y[:,None,:])
    C=np.zeros((len(ijk),8,33),int)
    i,a,b=ijk.T
    C[np.arange(len(i)),a]=Z[i];C[np.arange(len(i)),b]=-Z[i]
    C=C.reshape(len(i),-1)
    r=linprog(np.zeros(264),A_ub=-C,b_ub=-np.ones(len(i)),bounds=(None,None),method='highs-ds')
    if r.success:
        for scale in (1,128,65536):
            w=np.rint(r.x*scale).astype(np.int64)
            if max(abs(w))<10**14 and min(C@w)>=1:
                return {'weights':w.reshape(8,33).tolist()}
    sol=dual(C)
    if sol:return {'proofs':[[ijk[k].tolist()+[q] for k,q in sol]]}
    return {}

def solve(Z,Y):
    left=list(range(len(Z)));proofs=[]
    while left:
        proof=pair(Z,Y,left)
        if not proof:break
        proofs.append(proof)
        drop={i for i,*_ in proof}
        left=[i for i in left if i not in drop]
    return {'proofs':proofs} if proofs else full(Z,Y)
out={}
for s in seeds:
    x,y,_=data(s)
    sets={'R':[32],**{f'S{i}':[i] for i in range(32)},'M0':fold[0],'M1':fold[1]}
    for name,p in sets.items():
        Z=(x[p].reshape(-1,33)*8).astype(int)
        Y=np.tile(y.astype(int),(len(p),1))
        cert=solve(Z,Y)
        out[f'{s}/{name}']=cert
        print(s,name,'yes' if 'weights' in cert else len(cert.get('proofs',[])),flush=True)
with lzma.open('certificates.json.xz','wt') as f:json.dump(out,f,separators=(',',':'))
