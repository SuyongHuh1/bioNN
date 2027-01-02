"""Compare the previous program on development seeds plus all pre-F states."""
from run import Path,sp,tempfile,ThreadPoolExecutor,argparse,stages,build,prior
import pandas as pd
p=argparse.ArgumentParser()
p.add_argument('out',type=Path)
p.add_argument('--jobs',type=int,default=4)
p.add_argument('--headers',type=Path)
args=p.parse_args()
root=args.out.resolve()
assert root.exists() and Path(__file__).resolve().parents[5] not in (root,*root.parents)
start,n=stages['test']
with tempfile.TemporaryDirectory() as tmp:
    b=Path(tmp)
    cuts=build(b,args.headers,'verify.cpp')
    def worker(i):
        r=sp.run([b/'run',str(i),str(i+4)],input=cuts,text=True,capture_output=True)
        assert not r.returncode and not r.stderr,(i,r.stderr[-300:])
        return r.stdout
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows=list(pool.map(worker,range(start,start+n,4)))
    (root/'matched.csv').write_text('seed,identicalWeights,positive,changedArrivals\n'+''.join(rows))
v=pd.read_csv(root/'matched.csv')
assert len(v)==n and v.seed.nunique()==n
print('P and T identical prepared models',v.identicalWeights.sum(),'of',n)
print('positive selected contacts in non F-G commands, max per seed',v.positive.max())
print('different pre-F inputs or traces',v.changedArrivals.sum(),'of',n*88)
start,n=stages['dev']
with tempfile.TemporaryDirectory() as tmp:
    b=Path(tmp)
    cuts=prior.build(b,args.headers)
    def old(i):
        r=sp.run([b/'run',str(i),str(i+1)],input=cuts,text=True,capture_output=True)
        assert not r.returncode and not r.stderr,(i,r.stderr[-300:])
        return [line[6:] for line in r.stdout.splitlines(keepends=True) if line.startswith('trial,')]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows=list(pool.map(old,range(start,start+n)))
    oldfile=b/'old.csv'
    oldfile.write_text(prior.columns['trial']+'\n'+''.join(''.join(r) for r in rows))
    prev=pd.read_csv(oldfile)
new=pd.read_csv(root/'dev-f.csv')
key=['seed','kind','omit','start','phase','d']
cols=['N','A','B','AA','AB','BA','BB']
a=prev[prev.arm.isin(['solo','hold'])].set_index(key)[cols].sort_index()
b=new[(new.cell=='T')&(new.d<=3)].set_index(key)[cols].sort_index()
assert a.equals(b)
print('old sequence vs T matched dev cells',a.size)
