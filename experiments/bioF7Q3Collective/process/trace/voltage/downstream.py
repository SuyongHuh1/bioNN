"""Offline learnability & existence tests. No oracle parameters enter the circuit."""
from run import Path,sys,here,prev,tempfile,ThreadPoolExecutor,stages,build,sp,argparse
import numpy as np
import pandas as pd
from scipy.optimize import linprog
p=argparse.ArgumentParser()
p.add_argument('out',type=Path)
p.add_argument('--jobs',type=int,default=4)
p.add_argument('--headers',type=Path)
p.add_argument('--stats-only',action='store_true')
args=p.parse_args()
root=args.out.resolve()
assert here.parents[4] not in (root,*root.parents)
root.mkdir(parents=True,exist_ok=True)
start,n=stages['test']
cols=['z'+str(j) for j in range(48)]
def witness(x,y):
    # Independent margin verification. The classifier is affine in z.
    n,d=x.shape
    a=y[:,None]*x
    A=np.column_stack([-a,a,-y,np.ones(n)])
    A=np.vstack([A,np.r_[np.ones(2*d),0.,0.]])
    for method in ['highs-ipm','highs']:
        sol=linprog(np.r_[np.zeros(2*d+1),-1.],A_ub=A,b_ub=np.r_[np.zeros(n),1.],
                    bounds=[(0,None)]*(2*d)+[(None,None)]*2,method=method,options={'maxiter':2000})
        if not sol.success:continue
        w=sol.x[:d]-sol.x[d:2*d]
        margin=(y*(x@w+sol.x[-2])).min()/max(1.,abs(w).sum())
        if abs(margin+sol.fun)<1e-5:return max(0.,margin)
    raise ValueError('No reliable LP result.')
if not args.stats_only:
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        cuts=build(b,args.headers,'downstream.cpp')
        def worker(i):
            r=sp.run([b/'run',str(i),str(i+4)],input=cuts,text=True,capture_output=True)
            assert not r.returncode and not r.stderr,(i,r.stderr[-300:])
            assert len(r.stdout.splitlines())==768
            return r.stdout
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            rows=list(pool.map(worker,range(start,start+n,4)))
        (root/'downstream.csv').write_text('seed,cell,start,phase,d,e,fixed,h,y,ok,'+','.join(cols)+'\n'+''.join(rows))
t=pd.read_csv(root/'downstream.csv')
assert len(t)==n*192 and not t.duplicated(list(t)[:8]).any()
assert (t.y==(t.h^(t.e==(2-(t.start^(t.phase-1)))).astype(int))).all()
if not args.stats_only:
    vals=[]
    for seed,g in t[t.cell=='P'].groupby('seed'):
        z=g[cols].values
        y=1-2*g.y.values
        i=g.phase.eq(1).values
        vals.append([seed,witness(z[i],y[i]),witness(z,y)])
    pd.DataFrame(vals,columns=['seed','one','both']).to_csv(root/'margins.csv',index=False,float_format='%.10g')
lp=pd.read_csv(root/'margins.csv')
assert len(lp)==n
print('Separate G directly trained with both settled phase-1 F copies. Descriptive only.')
print('cell phase d N% AB% total% both worlds right, full /256')
for cell,q in t.groupby('cell'):
    for (phase,d),g in q.groupby(['phase','d']):
        a=g[g.e!=0]
        h=a.groupby(['seed','e','h','fixed']).ok.min()
        print(cell,phase,d,*np.round(np.r_[g[g.e==0].ok.mean(),a.ok.mean(),g.ok.mean(),h.mean()]*100,4),
              g.groupby('seed').ok.min().sum())
    print(cell,'both phases both lengths all points',q.groupby('seed').ok.min().sum())
print('P offline classifier using labels including test, one/both phases')
for v in [1e-6,1e-4,1e-3]:print(v,*lp[['one','both']].gt(v).sum())
print('medians',*lp[['one','both']].median())
if (root/'test-g.csv').exists():
    # Reconstruct the main experiment from raw voltages, both starting roles.
    z=t[t.e!=0].copy()
    z['event']=np.where(z.e==1,'A','B')
    ix=['seed','cell','phase','d','event','h','fixed']
    a,b=[z[z.start==i].set_index(ix).sort_index() for i in (0,1)]
    v=pd.read_csv(root/'test-g.csv')
    v=v[v.kind=='flip'].set_index(ix).sort_index()
    assert a.index.equals(b.index) and a.index.equals(v.index)
    error=abs(np.linalg.norm(a[cols].values-b[cols].values,axis=1)-v.post.values)
    assert error.max()<1e-9
    print('verified matched distances',len(v),'max error < 1e-9')
