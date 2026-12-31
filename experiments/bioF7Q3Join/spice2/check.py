"""한 번의 배움을 식과 견준다: 점수, 틀린 만큼, 흔적의 비, 축전기에 모인 양."""
import time; from real import *
if __name__=='__main__':
    X=[];Y=[];ez=[];zz=[];t=time.time(); xu=[];yu=[]
    for sd in range(5):
        m=Real(6,5,6,sd); m.fire=lambda *a: None; r=np.random.default_rng(sd); m.w[:,0]=np.where(r.random((2,4,6))<.5,r.random((2,4,6))*.7,0); m.u[:]=r.random((6,6))*.8; m.tr[:,0]=r.uniform(.2,1,6)
        for a in range(6):
            k=m.k; y=int(r.integers(4)); m.qw[:]=0; m.qu[:]=0; f=1-m.d['off']; U=2*(f*m.u[a]+m.d['off']*(m.ou[a]-1)); W=1.5*(f*(m.w[0,0]-m.w[1,0])+m.d['off']*(m.ow[0,0]-m.ow[1,0])); o=m.pass_(a,0,y); z=m.tr[a,0]/m.tr[:,0].max(); P=np.exp(o['b']-o['b'].max()); P/=P.sum(); e=np.eye(4)[y]-P
            zz.append((z,o['z'])); ez.append(o['e']/o['z']-e); g=e[y]>k['gate']
            if a==0 and sd==0: print('x',o['x'].round(2),(W@U).round(2),'gate',o['gate'],g)
            if g and o['gate']: X.append((3.2*z*(np.outer(e,U)-.06*W)/1.5).ravel()); Y.append(m.qw[0].ravel().copy()); xu.append(1.6*z*(e@W-.06*U-.05)); yu.append(m.qu[a].copy())
            elif g!=bool(o['gate']): print('gate differs',e[y])
    X,Y,xu,yu=map(lambda q: np.array(q).ravel(),(X,Y,xu,yu)); print('z',np.array(zz)[:8].round(3).tolist()); print('e err mean %.3f max %.3f'%(abs(np.array(ez)).mean(),abs(np.array(ez)).max()))
    for n,a,b in (('word',X,Y),('cue',xu,yu)): p=np.polyfit(a,b,1); print(n,'corr %.4f slope %.3f offset %.3f pulses, rms %.3f of %.3f'%(np.corrcoef(a,b)[0,1],p[0],p[1],(b-np.polyval(p,a)).std(),a.std()))
    print('seconds per pass',(time.time()-t)/30)
