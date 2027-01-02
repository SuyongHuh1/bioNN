"""Retrospective capacity check. No coefficients or task roles enter a model."""
from run import modes,here,Path,tempfile,sp,ThreadPoolExecutor,argparse
import pandas as pd
import numpy as np
p=argparse.ArgumentParser()
p.add_argument('folder',type=Path)
p.add_argument('--headers',type=Path)
p.add_argument('--jobs',type=int,default=4)
args=p.parse_args()
dest=args.folder.resolve()
assert here.parents[4] not in (dest,*dest.parents)
dest.mkdir(parents=True,exist_ok=True)
from margin import certify
with tempfile.TemporaryDirectory() as tmp:
    b=Path(tmp)
    for src,target in [('event.cpp','event.cpp'),('compose.cpp','modes.cpp')]:
        (b/target).write_bytes((here/src).read_bytes())
    modes.build(b,args.headers)
    cuts=modes.check(here.parent/'forget/cuts.txt','4c0d6fc83e871d0976c77f41f1dda532d8287516d70a2cfd253df00be3f39518')
    def worker(i):
        r=sp.run([b/'run',str(i),str(i+8)],input=cuts,capture_output=True,text=True)
        assert r.returncode==0 and not r.stderr,(i,r.stderr[-400:])
        assert len(r.stdout.splitlines())==400
        return r.stdout
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows=list(pool.map(worker,range(1853101,1853613,8)))
    raw=dest/'compose-state.csv'
    cols=['z'+str(j) for j in range(48)]
    raw.write_text('seed,d,key,h,'+','.join(cols)+'\n'+''.join(rows))
s=pd.read_csv(raw)
assert not s.duplicated(['seed','d','key','h']).any()
# NN at d=0 duplicates N at d=2, an exact consistency check.
assert np.array_equal(s[(s.key=='NN')&(s.d==0)][cols].values,s[(s.key=='N')&(s.d==2)][cols].values)
one=(s.key.str.len()==1).to_numpy().reshape(-1,50)
assert np.all(one==one[0])
rows=[]
for seed,x in s.groupby('seed'):
    z=x[cols].to_numpy()
    for event in 'AB':
        y=1-2*((x.h.to_numpy()+x.key.str.count(event).to_numpy())%2)
        i=one[0]
        a=certify(z[i],y[i])
        b=certify(z,y)
        assert b<=a+1e-6
        rows.append([seed,event,a,b])
out=pd.DataFrame(rows,columns=['seed','flip_event','one','combined'])
out.to_csv(dest/'compose-margin.csv',index=False,float_format='%.10g')
r=out.groupby('seed')[['one','combined']].min()
c=pd.read_csv(dest/'confirm-trial.csv')
c=c[(c.kind=='flip')&(c.phase!=3)&c.d.isin([0,3])]
ok=c.assign(F=(c.neutral+c.retain+c.change==6)&c.path.eq(6)&c.bad.eq(0)).groupby('seed').F.min()
assert r.index.equals(ok.index)
print('T flip, 512 seeds. Minimum margin across both assignments.')
for col in r:
    w=r[col]
    print(col,'min/median/max',*(format(q,'.8g') for q in np.quantile(w,[0,.5,1])))
    for thr in [1e-6,1e-4,1e-3]:
        print(col,'>',thr,'all',w.gt(thr).sum(),'of',len(w),'among F',w[ok].gt(thr).sum(),'of',ok.sum())
print('median combined/one',format((r.combined/r.one).median(),'.8g'))
