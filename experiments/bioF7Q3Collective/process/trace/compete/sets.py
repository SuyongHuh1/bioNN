"""After the same x, do different cells stay on depending on what came before? Overlap of the active sets, 1 = same cells. Descriptive, run after confirmation.
Also: how much of each winning tie follows the experienced direction."""
from compete import *
@njit(cache=True)
def mean_y(U,G,leak,K,sig,h,pre,L,sd,R):
    np.random.seed(sd); D=U.shape[1]; out=np.zeros(D)
    for _ in range(R):
        z=np.zeros(D); y=z.copy()
        for _ in range(12): z,y=step(z,U[0],G,y,leak,K,sig,h)
        for v in pre: z,y=step(z,U[v],G,y,leak,K,sig,h)
        for _ in range(L): z,y=step(z,U[3],G,y,leak,K,sig,h)
        out+=y
    return out/R
def one(t):
    i,w,g=t; U,G,F,m,leak,K,sig,h=make(i,w,G=g); r=[]
    for L in (1,2,4,6,8):
        A,B=[mean_y(U,G,leak,K,sig,h,np.array(seq(w,k)),L,i*9+k,64) for k in (0,1)]; r.append(A@B/np.sqrt((A@A)*(B@B)))
    return r
if __name__=='__main__':
    print('overlap after x repeated 1 2 4 6 8 times, 32 seeds')
    with Pool(2) as P:
        for w in ('start','order'):
            for g in ('own','none','shuf','mess','back'): print(f'{w:6s}{g:5s}',np.round(np.mean(P.map(one,[(i,w,g) for i in range(1836001,1836033)]),0),2),flush=True)
