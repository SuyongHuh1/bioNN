"""한 번의 배움을 식과 견준다: 틀린 만큼, 축전기에 모인 양(켜진 만큼 옅어짐 포함), 지우는 펄스 수."""
import time; from real4 import *
if __name__=='__main__':
    X=[];Y=[];xu=[];yu=[];ez=[];wp=[];Z=[];t=time.time(); n=0
    for sd in range(int(sys.argv[1]) if len(sys.argv)>1 else 6):
        m=Real(6,5,6,sd); m.fire=lambda *a: None; m.erase=lambda *a: None; r=np.random.default_rng(sd); m.w[:,0]=np.where(r.random((2,4,6))<.5,r.random((2,4,6))*.9,0); m.u[:]=r.random((6,6))*.8; m.tr[:,0]=r.uniform(.3,1,6)
        for a in range(6):
            k=m.k; y=int(r.integers(4)); m.qw[:]=0; m.qu[:]=0; f=1-m.d['off']; U=2*(f*m.u[a]+m.d['off']*(m.ou[a]-1)); W=1.5*(f*(m.w[0,0]-m.w[1,0])+m.d['off']*(m.ow[0,0]-m.ow[1,0])); o=m.pass_(a,0,y); n+=1; z=m.tr[a,0]/m.tr[:,0].max(); P=np.exp(o['b']-o['b'].max()); P/=P.sum(); e=np.eye(4)[y]-P; ez.append(o['e']/o['z']-e)
            if e[y]>k['gate'] and o['gate']: X.append((3.2*z*(np.outer(e,U)-(k['wd']*U+k['all'])*W)/1.5).ravel()); Z+=list(zip((3.2*z*np.outer(e,U)/1.5).ravel(),(-3.2*z*k['wd']*U*W/1.5).ravel(),(-3.2*z*k['all']*W/1.5).ravel())); Y.append(m.qw[0].ravel().copy()); xu.append(1.6*z*(e@W-k['ud']*U-k['co'])); yu.append(m.qu[a].copy()); wp+=[(k['wipe']*max(0,-e[v]-k['sure'])*z*32,o['wipe'][v]) for v in range(4) if v!=y]
    T3=np.array(Z); co=np.linalg.lstsq(T3,np.array(Y).ravel(),rcond=None)[0]; print('답 쪽을 나누면: 틀린 만큼 x 세포 %.3f, 켜진 만큼 옅어짐 %.3f, 모두 옅어짐 %.3f (식은 모두 1)'%tuple(co)); X,Y,xu,yu=map(lambda q: np.array(q).ravel(),(X,Y,xu,yu)); print('틀린 만큼의 차이: 평균 %.3f 가장 큰 것 %.3f'%(abs(np.array(ez)).mean(),abs(np.array(ez)).max()))
    for q,a,b in (('답 쪽 전하',X,Y),('단서 쪽 전하',xu,yu)): p=np.polyfit(a,b,1); print(q,'상관 %.4f 기울기 %.3f 치우침 %.3f펄스'%(np.corrcoef(a,b)[0,1],p[0],p[1]))
    w=np.array(wp); on=w[:,0]>.5; print('지우는 펄스: 식이 0인 %d번 가운데 회로도 0 %d번 | 식이 1 이상인 %d번: 차이 평균 %.2f, 가장 큰 것 %.2f펄스'%((~on).sum(),(w[~on,1]==0).sum(),on.sum(),abs(w[on,0]-w[on,1]).mean() if on.any() else 0,abs(w[on,0]-w[on,1]).max() if on.any() else 0),w[on][:10].round(1).tolist()); print('한 번에 %.2f초'%((time.time()-t)/n))
