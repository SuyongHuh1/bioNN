"""Post hoc decision-cost analysis, without fitting or selecting another gain."""
from pathlib import Path
import sys
from analyze import np,pd,weights,SEEDS
x=pd.read_csv(Path(sys.argv[1])/'test.csv')
z=x.query("d==0 and env=='both' and mix=='noBB' and point=='e6'")
W=weights()
def proj(arm):
    s=z[z.arm==arm].set_index('seed').sort_index()
    np.testing.assert_array_equal(s.index,SEEDS)
    # A is the only P-new target. B/C/D must actually emit the old symbol.
    a=(12*s.a).round().to_numpy()/12
    keep=((48*s.p).round().to_numpy()-12*a)/36
    assert np.all((keep>=0)&(keep<=1))
    return np.stack([a,keep,(a+keep)/2],axis=1)
def report(name,v):
    lo,hi=np.quantile(W@v,[.025,.975],axis=0)
    for key,m,l,h in zip(('new','keep','balanced'),v.mean(axis=0),lo,hi):
        print(name,key,*(f'{t:.8f}' for t in (m,l,h)))
control=proj('split')
q=proj('q8')
for s in ('native','split','direct','pair','thin','early','q8'):
    report(s,proj(s))
delta=q-control
report('q8_minus_split',delta)
gain=delta[:,1]
loss=-delta[:,0]
assert (W@loss>0).all() and (W@gain>0).all()
def ratio(title,num,den):
    l,h=np.quantile((W@num)/(W@den),[.025,.975])
    print(title,*(f'{x:.8f}' for x in (num.mean()/den.mean(),l,h)))
ratio('cost_ratio_at_one_quarter',3*gain,loss)
ratio('prevalence_at_equal_cost',gain,loss+gain)
