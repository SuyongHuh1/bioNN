"""Post-hoc representability diagnostic, no oracle coefficients enter the circuit."""
from run import arms,cols,Path
import numpy as np
import pandas as pd
from scipy.optimize import linprog
import sys
root=Path(sys.argv[1])
t=pd.read_csv(root/'test-trial.csv')
s=pd.read_csv(root/'test-state.csv')
assert s.columns.tolist()==cols['state'].split(',')
assert len(s)==18432 and not s.duplicated(['arm','seed','d','event','history']).any()
assert (t.path==6).all() and not s.bad.any() and not t.bad.any()
u=t[t.d.isin([0,3])].copy()
assert (u.firstDiff==u.zDiff).all() and (u.firstDiff==u.writeDiff).all()
u['pct']=(u.neutral+u.retain+u.change)*100/6
print('T d=0,3. Phase 3 is scrambled. Mean over starts and lengths within seed.')
for kind in ['flip','set']:
    v=u[(u.arm=='T')&u.kind.str.startswith(kind)].copy()
    x=v.groupby(['seed','phase'])[['contrast','pct']].mean()
    for i in [1,2,3]:
        a=x.xs(i,level='phase')
        b=v[v.phase==i]
        print(kind,i,'N,keep,modify,F%',*[round(q,6) for q in
              [50*b.neutral.mean(),50*b.retain.mean(),50*b.change.mean(),a.pct.mean()]],
              'all-six rows',b.pct.eq(100).sum(),len(b))
        if kind=='flip':
            print('mean C, positive seeds',round(a.contrast.mean(),8),a.contrast.gt(0).sum())
    diff=x.xs(2,level='phase')-x.xs(3,level='phase')
    for c in (['contrast','pct'] if kind=='flip' else ['pct']):
        d=diff[c]
        print(c,'paired difference mean +/0/-',round(d.mean(),8),(d>1e-8).sum(),(abs(d)<=1e-8).sum(),(d< -1e-8).sum())

# Optimize gamma subject to y (Z w + b) >= gamma and sum |w| <= 1.
# We verify the achieved margin directly in the original coordinates.
def certify(z,y):
    n,p=z.shape
    yz=y[:,None]*z
    A=np.block([[-yz,yz,-y[:,None],np.ones((n,1))],
                [np.ones((1,p)),np.ones((1,p)),np.zeros((1,1)),np.zeros((1,1))]])
    sol=linprog(np.r_[np.zeros(2*p+1),-1.],A_ub=A,b_ub=np.r_[np.zeros(n),1.],
                bounds=[(0,None)]*(2*p)+[(None,None),(None,None)],method='highs',
                options={'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8})
    assert sol.success,sol.message
    w=sol.x[:p]-sol.x[p:2*p]
    scale=max(1.,abs(w).sum())
    val=(y*(z@w+sol.x[-2])).min()/scale
    assert abs(val+sol.fun)<1e-6
    return max(val,0.)
print('Flip oracle over 12 states. Both worlds must have verified margin > 1e-4.')
print('arm passes lower-world margin q0 q50 q100, median/max ||delta||2')
rows=[]
for arm in arms:
    x=s[s.arm==arm].sort_values(['seed','d','event','history'])
    assert x.groupby('seed').size().eq(12).all()
    assert (x[['d','event','history']].to_numpy().reshape(-1,12,3)==
            np.array([[d,e,h] for d in (0,3) for e in range(3) for h in range(2)])).all()
    z=x[['z'+str(i) for i in range(48)]].to_numpy().reshape(-1,12,48)
    r=z.reshape(-1,2,3,2,48)
    delta=np.linalg.norm((r[:,:,1,0]-r[:,:,1,1])-(r[:,:,2,0]-r[:,:,2,1]),axis=-1)
    check=u[(u.arm==arm)&(u.kind=='flip')&(u.phase==1)&(u.start==0)].sort_values(['seed','d'])
    assert np.allclose(delta.ravel(),check.delta,atol=1e-9)
    if arm in 'LR':
        # max possible lower margin <= min_d ||delta_d||_infty / 4.
        assert delta.max()/4 < 1e-4
        print(arm,'analytic upper bound only, 0 above threshold, median and max delta', *(format(q,'.8g') for q in [np.median(delta),delta.max()]))
        continue
    scores=[]
    for seed,h in zip(x.seed.unique(),z):
        y=np.array([[1,-1,1,-1,-1,1]*2,[1,-1,-1,1,1,-1]*2])
        m=[certify(h,label) for label in y]
        scores.append(min(m))
        rows.append([arm,seed,*m])
    print(arm,np.count_nonzero(np.array(scores)>1e-4),
          *('%.8g'%v for v in [*np.quantile(scores,[0,.5,1]),np.median(delta),delta.max()]))
pd.DataFrame(rows,columns=['arm','seed','world0','world1']).to_csv(root/'witness.csv',index=False,float_format='%.10g')
