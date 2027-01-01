from first import *
out=Path(sys.argv[1])
for file,start,n in [('dev',77001,4),('test',77101,256)]:
    x=pd.read_csv(out/('audit-'+file+'.csv'))
    assert len(x)==48*n and x.seed.unique().tolist()==list(range(start,start+n))
    assert np.isfinite(x.select_dtypes('number')).all().all()
    assert not x.duplicated(['seed','d','high','a','b','inv']).any()
    assert (x.calls==1641).all()
    print(file,'train calls and mismatches',x.calls.sum(),x.mismatch.sum(),'max gap',x.gap.max(),
          'test calls and mismatches',len(x)*6,x.testMiss.sum(),'max error',x.error.max())
    print(file,'reduced pass',bool(x.error.max()<.0001 and x.testMiss.sum()==0))
x['joint']=x.ctrl*x.pre*x.post
x['resetJoint']=x.ctrl*x.resetPre*x.resetPost
z=x.groupby(['inv','seed'])[['base','ctrl','pre','post','hold','joint','resetPre','resetPost','resetHold','resetJoint']].min().reset_index()
csv(z,out/'audit-primary.csv')
for inv,g in z.groupby('inv'):
    p=g.joint.mean()
    print('inverse',inv,'success',int(g.joint.sum()),'Wilson',max(0.,wilson(p)),min(1.,1-wilson(1-p)),
          'support',bool(p>=.8 and wilson(p)>.7))
    print('all 24 trials per seed',g.drop(columns=['seed','inv']).sum().to_dict())
    print('directional reset hold',x[x.inv==inv].resetHold.mean())
csv(x.groupby(['inv','d','high'])[['base','ctrl','pre','post','hold','joint','resetPre','resetPost','resetHold','resetJoint']].mean().reset_index(),out/'audit-means.csv')
digest(out,['audit-'+n+'.csv' for n in ('dev','test','means','primary')])
