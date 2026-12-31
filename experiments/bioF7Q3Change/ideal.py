"""Does the best possible memory have the two new properties? Exact sums over every hidden state. Two cues a and b, one context, four answers.
Hidden: same kind or not (prob s, from what they lived elsewhere); the kind's answer may change between events (h each time); each cue is an exception with prob x and then keeps an answer of its own; a record is wrong with prob e.
order    : b:v a:v b:u  against  b:u a:v b:v. the same three records, only b's two in the other order.
agreement: how much the last b:u adds, after b:v a:v (they agreed) against after b:u a:v (they never did)."""
import itertools, numpy as np
V=4; u,v=0,1
def post(ev,s,h,x,e):      # P(answer of a now) after the events; ev = [(who,answer)]
    n=len(ev); T=np.full((V,V),h/(V-1)); np.fill_diagonal(T,1-h); say=np.full((V,V),e/(V-1)); np.fill_diagonal(say,1-e); P=np.zeros(V)
    for same in (1,0):
        ps=s if same else 1-s
        for ea in (None,*range(V)):          # an exception's own answer, or none
            for eb in (None,*range(V)):
                w=ps*(1-x if ea is None else x/V)*(1-x if eb is None else x/V); K=np.full((V,V),1/V**2) if not same else np.eye(V)/V      # joint of the two kinds' answers
                for i,(who,o) in enumerate(ev):
                    if i: K=(np.einsum('ij,ik->kj',np.einsum('ij,jk->ik',K,T),T) if not same else np.diag(T.T@np.diag(K)))
                    own=ea if who=='a' else eb; l=say[:,o] if own is None else np.full(V,say[own,o]); K=K*(l[:,None] if who=='a' else l[None])
                K=K*w; P+= K.sum(1) if ea is None else np.eye(V)[ea]*K.sum()
    return P/P.sum()
d=lambda ev,p: (lambda P: np.log(P[u]/P[v]))(post(ev,*p))
if __name__=='__main__':
    A,B='a','b'; g=dict(s=(.2,.5,.8,.95),h=(0,.01,.05,.1,.2),x=(0,.01,.05,.1,.2),e=(.02,.1,.25)); R=[]
    for p in itertools.product(*g.values()):
        order=d([(B,v),(A,v),(B,u)],p)-d([(B,u),(A,v),(B,v)],p); agr=d([(B,v),(A,v),(B,u)],p)-d([(B,v),(A,v)],p); nev=d([(B,u),(A,v),(B,u)],p)-d([(B,u),(A,v)],p); R.append((*p,order,agr,nev))
    R=np.array(R); h,x=R[:,1],R[:,2]
    print('all',len(R)); ok=R[:,4]>1e-9; print('order: h=0 holds',ok[h==0].sum(),'/',(h==0).sum(),' max|diff|',abs(R[h==0,4]).max().round(6),'| h>0 holds',ok[h>0].sum(),'/',(h>0).sum())
    ag=R[:,5]-R[:,6]>1e-9
    for n,m in (('h=0,x=0',(h==0)&(x==0)),('h=0,x>0',(h==0)&(x>0)),('h>0,x=0',(h>0)&(x==0)),('h>0,x>0',(h>0)&(x>0))): print('agreement',n,ag[m].sum(),'/',m.sum(),'mean pull agreed',R[m,5].mean().round(3),'never',R[m,6].mean().round(3))
    m=(h>0)&~ag; print('fails with h>0 (s,h,x,e):',R[m][:12,:4].tolist(),m.sum())
    # longer agreement: does it raise the pull?
    for k in (1,2,4,8):
        p=(.9,.05,.05,.1); H=[(B,v),(A,v)]*k; N=[(B,u),(A,v)]*k; print('times',k,'pull after agreeing',round(d(H+[(B,u)],p)-d(H,p),2),'level',round(d(H+[(B,u)],p),2),'| twice',round(d(H+[(B,u)]*2,p),2),'|| never agreed: pull',round(d(N+[(B,u)],p)-d(N,p),2),'level',round(d(N+[(B,u)],p),2),'twice',round(d(N+[(B,u)]*2,p),2))
