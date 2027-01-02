"""Independent T run. Reuse all training, examination and cell sources."""
from run import modes,here,Path,tempfile,sp,ThreadPoolExecutor,argparse,cols
import numpy as np
import pandas as pd
p=argparse.ArgumentParser()
p.add_argument('folder',type=Path)
p.add_argument('--headers',type=Path)
p.add_argument('--jobs',type=int,default=4)
p.add_argument('--stats-only',action='store_true')
args=p.parse_args()
dest=args.folder.resolve()
assert here.parents[4] not in (dest,*dest.parents)
dest.mkdir(parents=True,exist_ok=True)
n=512
if not args.stats_only:
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)
        for src,target in [('event.cpp','event.cpp'),('confirm.cpp','modes.cpp')]:
            (b/target).write_bytes((here/src).read_bytes())
        modes.build(b,args.headers)
        cuts=modes.check(here.parent/'forget/cuts.txt','4c0d6fc83e871d0976c77f41f1dda532d8287516d70a2cfd253df00be3f39518')
        def worker(i):
            r=sp.run([b/'run',str(i),str(i+2)],input=cuts,capture_output=True,text=True)
            assert r.returncode==0 and not r.stderr,(i,r.stderr[-400:])
            data={'trial':[],'double':[]}
            for line in r.stdout.splitlines(keepends=True):
                k,row=line.split(',',1)
                data[k].append(row)
            assert [len(data[k]) for k in data]==[288,48]
            return data
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            rows=list(pool.map(worker,range(1853101,1853101+n,2)))
        for k,h in [('trial',cols['trial']),('double','seed,kind,start,phase,d,clamp,KK,KM,MK,MM,NN,bad')]:
            (dest/('confirm-'+k+'.csv')).write_text(h+'\n'+''.join(''.join(a[k]) for a in rows))
t=pd.read_csv(dest/'confirm-trial.csv')
u=pd.read_csv(dest/'confirm-double.csv')
keys=['seed','kind','start','phase','d']
for df,num in [(t,144),(u,24)]:
    assert not df.duplicated(keys).any() and len(df)==num*n
    assert sorted(df.seed.unique())==list(range(1853101,1853101+n))
    assert df.groupby('seed').size().eq(num).all()
t['pct']=(t.neutral+t.retain+t.change)*100/6
t['F']=t.pct.eq(100)&t.path.eq(6)&t.bad.eq(0)
t['FG']=t.F&t.via.eq(6)
t['FD']=t.F&t.direct.eq(6)
p=t[t.d.isin([0,3])&(t.phase!=3)].merge(u,on=keys+['bad'],validate='1:1')
assert len(p)==len(u) and p[p.F].via.eq(p[p.F].clamp).all()
assert (p.firstDiff==p.zDiff).all() and (p.zDiff==p.writeDiff).all()
p['ceiling']=p.clamp.eq(6)
p['C']=p[['KK','KM','MK','MM']].min(axis=1).eq(2)&p.bad.eq(0)
p['NC']=p.NN.eq(2)
p['FC']=p.C&p.F
print('T 16x, n',n,'failed seeds',t[t.bad!=0].seed.nunique(),'peak/worst',t.peak.max(),t.worst.max())
ix=np.random.default_rng(1853000).integers(0,n,(20000,n))
for mode in ['flip','set']:
    x=t[t.kind.str.startswith(mode)]
    a=p[p.kind.str.startswith(mode)]
    def score(ds,ctrl=False):
        q=x[x.d.isin(ds)&x.phase.ne(2 if ctrl else 3)].groupby('seed')
        assert q.size().eq(len(ds)*4*(1+(mode=='set'))).all() and len(q)==n
        return q[['F','FG','FD']].min().astype(int)
    g=score([0,3])
    c=score([0,3],True)
    for col in g:
        d=(g[col]-c[col]).to_numpy()
        m=g[col].mean()
        z=1.959963984540054
        ci=(m+z*z/(2*n)+np.array([-1,1])*z*np.sqrt(m*(1-m)/n+z*z/(4*n*n)))/(1+z*z/n)
        q=.05/12
        di=np.quantile(d[ix].mean(axis=1),[q,1-q])
        print(mode,col,g[col].sum(),'pct & Wilson',*(np.round(100*np.r_[m,ci],3)),
              'scrambled',c[col].sum(),'diff pp & paired CI',*np.round(100*np.r_[d.mean(),di],3),
              'pass',bool(ci[0]>=.80 and di[0]>0))
    print('d F FG FD')
    for ds in [[0],[1],[2],[3],[4],[7],[8],[9],[7,8,9],[0,1,2,3,4,7,8,9]]:
        print(ds,*score(ds).sum())
    print('phase F FG | %N keep modify F | firstDiff zDiff writeDiff /total')
    for phase in [1,2]:
        r=a[a.phase==phase]
        print(phase,*r.groupby('seed')[['F','FG']].min().sum(),'|',
            *np.round([50*r.neutral.mean(),50*r.retain.mean(),50*r.change.mean(),r.pct.mean()],4),
            '|',r.firstDiff.sum(),r.zDiff.sum(),r.writeDiff.sum(),4*len(r))
    print('ceiling composition NN F&composition',*a.groupby('seed')[['ceiling','C','NC','FC']].min().sum())
    print('double %KK KM MK MM NN',*np.round(50*a[['KK','KM','MK','MM','NN']].mean(),3))
