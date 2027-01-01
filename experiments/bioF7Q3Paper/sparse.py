"""성긴 세계(단서 384, 종류 48)에서 메모리가 왜 해가 되나. 세포 수와 경험의 양을 따로 움직인다. python3 sparse.py why 첫시드 수"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']; from ai import *
S0=dict(A=384,K=48)
VAR={'그대로':(S0,{}),'세포 64':(S0,dict(D=64)),'세포 128':(S0,dict(D=128)),'상황 32':({**S0,'G':32},{}),'상황 32, 세포 128':({**S0,'G':32},dict(D=128)),'단서 1536':({**S0,'A':1536},{}),'단서 1536, 세포 128':({**S0,'A':1536},dict(D=128)),'종류 24':(dict(A=384,K=24),{}),'종류 24, 세포 64':(dict(A=384,K=24),dict(D=64))}
def one(j):
    s,n,dev=j; wk,k=VAR[n]; W=world(s,**wk); T=told(W,grown(W,s,dev,**k)); c=np.array(W['c']).astype(str); u=c=='안 겪음'; y=W['y'][u]; x=T[u][:,:,0]; q=near(W,20)[u]@LOGW; L=senses(W)[u]
    p=np.exp(x-x.max(1,keepdims=True)); p/=p.sum(1,keepdims=True); own=T[~u]; 
    return [(x.argmax(1)==y).mean(),p.max(1).mean(),(q.argmax(1)==y).mean(),(np.sort(x,1)[:,-1]-np.sort(x,1)[:,-2]).mean()]
if __name__=='__main__':
    q,lo,n=ARGS[0],int(ARGS[1]),int(ARGS[2]); print('겪지 않은 물음만. 세포의 답이 맞은 비율, 세포가 스스로 매긴 확률, 앞선 정도(1이 26 mV) | 검색이 맞은 비율')
    for d in (['ideal',DV['']] if q=='why' else [DV['']]):
        for v in VAR:
            with ProcessPoolExecutor(2) as ex: R=np.array(list(ex.map(one,[(lo+i,v,d) for i in range(n)])))
            m=R.mean(0); print(f'{d[:6]:7s}{v:18s} 맞음 {100*m[0]:.1f} ± {196*R[:,0].std()/n**.5:.1f} 스스로 {100*m[1]:.1f} 앞섬 {m[3]:.2f} | 검색 {100*m[2]:.1f}',flush=True)
