"""Explain reversal errors from signed candidate margins, never train from LP output."""
from run import Path,build,here,sp,tempfile,ThreadPoolExecutor,argparse,stages
import numpy as np
import pandas as pd
import sys
sys.path.insert(0,str(here.parent/'contingency'))
from margin import certify
p=argparse.ArgumentParser()
p.add_argument('out',type=Path)
p.add_argument('--jobs',default=4,type=int)
p.add_argument('--headers',type=Path)
p.add_argument('--stats-only',action='store_true')
args=p.parse_args()
root=args.out.resolve()
assert here.parents[4] not in (root,*root.parents)
root.mkdir(parents=True,exist_ok=True)
start,n=stages['test']
keys=['seed','omit','start','phase','d']
pairs=['AA','AB','BA','BB']
cols=['z'+str(i) for i in range(48)]
if not args.stats_only:
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        cuts=build(b,args.headers,'corners.cpp')
        def worker(i):
            r=sp.run([b/'run',str(i),str(i+4)],input=cuts,text=True,capture_output=True)
            assert r.returncode==0 and not r.stderr,(i,r.stderr[-500:])
            data={'margin':[],'state':[]}
            for line in r.stdout.splitlines(keepends=True):
                k,v=line.split(',',1)
                data[k].append(v)
            assert len(data['margin'])==128 and len(data['state'])==280
            return data
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            rows=list(pool.map(worker,range(start,start+n,4)))
        for k,header in [('state',['seed','d','j','h']+cols),
                         ('margin',keys+[a+str(h)+f for a in pairs for h in [0,1] for f in ['margin','ok']])]:
            (root/('corner-'+k+'.csv')).write_text(','.join(header)+'\n'+''.join(''.join(a[k]) for a in rows))
    s=pd.read_csv(root/'corner-state.csv').sort_values(['seed','d','j','h'])
    assert len(s)==n*70 and not s.duplicated(['seed','d','j','h']).any()
    out=[]
    for seed,t in s.groupby('seed'):
        z=t[cols].to_numpy()
        for w in range(2):
            target=np.where(t.h.to_numpy()==0,1,-1)*np.where(t.j.isin([2-w,4,5]),-1,1)
            proper=certify(z,target)
            for j in range(4):
                # Only change the labels of the one omitted physical pair.
                y=np.where(t.j==j+3,-target,target)
                out.append([seed,w,j,proper,certify(z,y)])
    pd.DataFrame(out,columns=['seed','world','omit','rule','contrary']).to_csv(
        root/'corner-lp.csv',index=False,float_format='%.10g')
a=pd.read_csv(root/'corner-margin.csv')
t=pd.read_csv(root/'test-trial.csv')
t=t[(t.kind=='flip')&(t.arm=='hold')][keys+pairs]
assert len(a)==len(t)==n*32
x=a.merge(t,on=keys,validate='1:1')
assert len(x)==len(a)
for q in pairs:
    assert (x[q]==x[q+'0ok']+x[q+'1ok']).all()
print('Independently matched complete test counts:',len(x)*4)
v=x[[q+str(h)+'margin' for q in pairs for h in [0,1]]].to_numpy().reshape(len(x),4,2)
k=v.mean(axis=2)
held=k[np.arange(len(k)),x.omit.to_numpy()]
seen=(k.sum(axis=1)-held)/3
coupling=k.mean(axis=1)
assert np.allclose(held,4*coupling-3*seen)
for label,c in [('mean interaction',coupling),('mean trained pair contrast',seen),
                ('mean omitted pair contrast',held),('necessary threshold (.75 seen)',.75*seen)]:
    g=pd.Series(c).groupby(x.seed).mean()
    print(label,'avg / positive seeds',round(c.mean(),8),int((g>0).sum()))
print('held signed contrast nonpositive',int((held<=0).sum()),'of',len(x))
print('positive trained contrast and nonpositive held',int(((seen>0)&(held<=0)).sum()))
w=pd.read_csv(root/'corner-lp.csv')
assert len(w)==n*8 and w.groupby('seed').size().eq(8).all()
g=w.groupby('seed')[['rule','contrary']].min()
for e in [1e-6,1e-4,1e-3]:
    print('threshold',e,'proper both worlds; both completions all folds',
          g.rule.gt(e).sum(),g.min(axis=1).gt(e).sum())
print('lowest across worlds/omissions, medians',*np.round(g.median(),8))
