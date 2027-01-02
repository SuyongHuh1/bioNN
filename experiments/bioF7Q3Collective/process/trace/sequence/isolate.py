"""Check loss vs the same single-event opportunities in hold without double updates."""
from run import Path,build,sp,tempfile,ThreadPoolExecutor,argparse,stages,word
import numpy as np
import pandas as pd
p=argparse.ArgumentParser()
p.add_argument('out',type=Path)
p.add_argument('--jobs',default=4,type=int)
p.add_argument('--headers',type=Path)
p.add_argument('--stats-only',action='store_true')
args=p.parse_args()
root=args.out.resolve()
assert root.exists() and Path(__file__).resolve().parents[5] not in (root,*root.parents)
start,n=stages['test']
keys=['seed','kind','start','phase','d']
if not args.stats_only:
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        cuts=build(b,args.headers,'isolate.cpp')
        def worker(i):
            r=sp.run([b/'run',str(i),str(i+4)],input=cuts,text=True,capture_output=True)
            assert r.returncode==0 and not r.stderr,(i,r.stderr[-500:])
            assert len(r.stdout.splitlines())==160
            return r.stdout
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            rows=list(pool.map(worker,range(start,start+n,4)))
        (root/'half.csv').write_text(','.join(keys+word[:7])+'\n'+''.join(rows))
a=pd.read_csv(root/'half.csv')
b=pd.read_csv(root/'test-trial.csv')
b=b[b.arm=='hold'].copy()
assert not a.duplicated(keys).any() and len(a)==40*n
x=b.merge(a,on=keys,validate='m:1',suffixes=('','_half'))
assert len(x)==len(b)==160*n
print('Matched same singles, 30,720 without double writes vs 61,440 hold; exploratory.')
print('task subset %without %with delta pp, descriptive paired 95% interval, improved tied worse')
ix=np.random.default_rng(1862000).integers(0,n,(20000,n))
for k in ['flip','set','order']:
    g=x[x.kind.str.startswith(k)]
    if k=='order':g=g[g.omit.isin([1,2])]
    for label in ['single','held','rest']:
        def score(suffix):
            if label=='single':v=g[[j+suffix for j in word[:3]]].mean(axis=1)
            else:
                z=g[[j+suffix for j in word[3:7]]].to_numpy()
                mask=g.omit.to_numpy()[:,None]==np.arange(4)
                v=pd.Series(z[mask if label=='held' else ~mask].reshape(len(g),-1).mean(axis=1),index=g.index)
            r=v.groupby(g.seed).mean()/2
            assert len(r)==n
            return r
        u,v=score('_half'),score('')
        d=(v-u).to_numpy()
        print(k,label,*np.round(np.r_[u.mean(),v.mean(),d.mean(),np.quantile(d[ix].mean(axis=1),[.025,.975])]*100,3),
              (d>1e-8).sum(),(abs(d)<=1e-8).sum(),(d< -1e-8).sum())
