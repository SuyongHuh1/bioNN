import numpy as np
rng=np.random.default_rng(0)
W=dict(A=('S',1,1,1),B=('S',1,-1,-1),C=('E',1,1,-1),D=('E',1,-1,-1))
def run(eta,seq,w,mode,a=9/16,b=15/64):
    mid,ys,ye,yp=W[w];N={'S':{0:[0,1,2],1:[0,1],2:[0,2]},'E':{0:[0,1],1:[0,1,2],2:[1,2]}}[mid]
    c=1-a;s=a-b;M=-np.ones(3);last=[-1]*3;held=[-1]*3;prev=-1;cur=-1;out=[]
    Y=[ys,ye,yp]
    for i in seq:
        y=Y[i%3] if i<3 else -Y[i%3]      # i>=3: a fluke, the opposite of truth
        i%=3
        if i!=cur: prev,cur=cur,i
        k=i
        if prev>=0 and prev in N[i]:
            L=held if mode=='held' else last
            if mode!='none' and L[prev]!=L[i]: k=prev
        d=eta*(y-M[i]);M=M+d*(b+c*(np.arange(3)==i)+s*np.array([k in N[j] or k==j for j in range(3)]))
        last[i]=y;held[i]=1 if M[i]>0 else -1
        out.append(M.copy())
    return np.array(out),np.array(Y)
for mode in ['held','last','none']:
  for eta in [.2,.25,.3,.35,.4,.45,.5,.6,1]:
    r={}
    for kS,kE in [(2,2),(3,3),(4,4),(6,6),(3,12)]:
        ok=[]
        for w in W:
            o,Y=run(eta,[0]*kS+[1]*kE,w,mode);ok.append((o[-1]*Y).min())
        r[f'S{kS}E{kE}']=round(min(ok),2)
    # irregular mixes, all points after 4 each
    bad=0;n=0;mn=9
    for t in range(200):
        seq=[0]*3+list(rng.integers(0,2,40))
        for w in W:
            o,Y=run(eta,seq,w,mode);e=np.cumsum(np.array(seq)==1);z=(o*Y).min(1)[(e>=4)];n+=len(z);bad+=(z<=0).sum();mn=min(mn,z.min())
    # fluke on settled old state: S shows new once then E/P/S old
    o,_=run(eta,[0],'A',mode);fl=-o[0].max()
    print(mode,eta,r,'mix fail %.3f min %.2f'%(bad/n,mn),'one-shot keeps old by %.2f'%fl)
