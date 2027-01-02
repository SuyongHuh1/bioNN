"""What the flow ties become, and whether the arms really hold different ties."""
import numpy as np
from ties import *
n=np.linalg.norm; R=[]; S=[]
for i in range(1835001,1835033):
    U,G,F,m,_,_=make(i,'start'); sh=make(i,'start',G='shuf')[1]; ms=make(i,'start',G='mess')[1]; tw=make(i,'start',G='twist')[1]
    V=np.linalg.svd((U-U.mean(0)).T,full_matrices=False)[0][:,:5]; W=np.linalg.qr(U.T)[0]
    R.append([n(G@V-.4*V)/n(.4*V),n(G-G@W@W.T)/n(G),n(G-G.T)/n(G+G.T)]); S.append([n(G-q)/n(G) for q in (sh,ms,tw)]+[n(G@V-q@V)/n(G@V) for q in (sh,ms,tw)])
print('on experienced differences: distance of G from 0.4x ; part of G outside the six inputs ; antisymmetric share',np.round(np.mean(R,0),3))
print('G(own) minus G(shuf, mess, twist), whole ; then only on experienced differences',np.round(np.mean(S,0),3))
