import numpy as np
W=dict(A=('S',1,1,1),B=('S',1,-1,-1),C=('E',1,1,-1),D=('E',1,-1,-1))
NB={'S':[{0,1,2},{0,1},{0,2}],'E':[{0,1},{0,1,2},{1,2}]}
def run(eta,seq,w,mode,a,b,prev0):
    mid,ys,ye,yp=W[w];N=NB[mid];c=1-a;s=a-b;M=-np.ones(3);last=[-1]*3;lead={};cur=prev0;prev=-1;out=[];Y=[ys,ye,yp]
    for q in seq:
        i=q%3;y=Y[i]*(1 if q<3 else -1)
        if i!=cur:prev,cur=cur,i
        k=i
        if prev>=0 and prev in N[i] and mode!='none':
            ok=last[prev]!=last[i] and (mode!='lead' or lead.get(frozenset((prev,i)))==prev)
            if mode=='leadM': ok=(M[prev]>0)!=(M[i]>0) and lead.get(frozenset((prev,i)))==prev
            if ok:k=prev
        if y!=last[i]:
            for j in range(3):
                if j!=i:
                    f=frozenset((i,j))
                    # first of the two to change keeps the lead until both agree
                    if last[j]!=y: lead[f]=i
        d=eta*(y-M[i]);M=M+d*(b+c*(np.arange(3)==i)+s*np.array([k in N[j] for j in range(3)]));last[i]=y;out.append(M.copy())
    return np.array(out),np.array(Y)
if __name__=='__main__':
  for mode in ['last','lead','leadM','none']:
   for a,b in [(9/16,15/64),(.6,.25),(.6,.2),(.625,.25),(.625,.2)]:
    for eta in [.3,.4,.45]:
      rng=np.random.default_rng(1);r={}
      for kS,kE in [(2,2),(3,3),(3,6),(3,24),(6,6)]:
        r[f'{kS},{kE}']=round(min((lambda o,Y:(o[-1]*Y).min())(*run(eta,[0]*kS+[1]*kE,w,mode,a,b,p)) for w in W for p in (1,2)),2)
      z=[];z12=[]
      for t in range(150):
        seq=[0]*3+list(rng.integers(0,2,24))
        for w in W:
          o,Y=run(eta,seq,w,mode,a,b,rng.integers(1,3));m=(o*Y).min(1);z12.append(m[14]);z.append(m[-1])
      print(mode,round(a,3),round(b,3),eta,{k:float(v) for k,v in r.items()},'mix12 fail %.3f mix24 fail %.3f min %.2f'%(np.mean(np.array(z12)<=0),np.mean(np.array(z)<=0),min(z)))
