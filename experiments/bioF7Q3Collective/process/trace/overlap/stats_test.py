from stats_overlap import *
def main(b):
    for file,start,n in [('test2-dev.csv',79001,4),('test2.csv',79101,256)]:
        x=pd.read_csv(b/file)
        assert len(x)==2016*n and x.seed.unique().tolist()==list(range(start,start+n))
        assert np.isfinite(x.select_dtypes('number')).all().all()
        assert not x.duplicated(['seed','d','arm','reps','i','j','a','k']).any()
        goal=np.take([3,7,6],x.a)
        assert x.ok.eq(x.ctrl*x.pre*(x.hit==goal)*(x.keep==(7^goal))).all()
        e=x.query('diag==1')
        print(file,'max verified error',e.err.max(),'rows',len(e))
        assert e.err.max()<1.e-5
    keys=['d','arm','reps','k']
    x['recover']=(x.graph==3).astype(int)
    x['p3']=(x.p==3).astype(int)
    x['current']=(x.hit&np.left_shift(1,x.a)).gt(0)
    x['positive']=(x.worst>0).astype(int)
    far=np.left_shift(1,2-x.a)
    x['direct']=np.where(x.a!=1,(x.hit&2)>0,np.nan)
    x['spill']=np.where(x.a!=1,(x.hit&far)>0,np.nan)
    x['protect']=np.where(x.a!=1,(x.keep&far)>0,np.nan)
    x['diff']=x.direct-x.spill
    x['farMargin']=np.where(x.a!=1,x.after,np.nan)
    x['qEnd']=np.where(x.a!=1,x.q,np.nan)
    x['half']=np.where(x.a!=1,x.after==0,np.nan)
    cols='ctrl pre splits seen writes freshWorst p p3 current stable direct spill protect diff qEnd farMargin half ok'.split()
    f=x.groupby(keys+['seed'])
    v=f[cols].mean()
    v['joint']=f.ok.min()
    v['recover']=f.recover.min()
    v['strict']=f.positive.min()*v.joint
    v['weakest']=f.worst.min()
    assert not v.isna().any().any()
    v=v.reset_index()
    W=weights(20270125)
    rows=[]
    for key,s in v.groupby(keys):
        assert s.seed.nunique()==len(s)==256
        q=dict(zip(keys,key))|s[cols+['joint','recover','strict']].mean().to_dict()
        q['N']=s.joint.sum();q['lo'],q['hi']=interval(q['joint'])
        q['rlo'],q['rhi']=interval(q['recover'])
        q['dl'],q['dh']=ci(W,s['diff'])
        q['weakestMedian']=s.weakest.median()
        q['behavior']=int(q['joint']>=.8 and q['lo']>.7 and q['dl']>0)
        q['group']=int(q['recover']>=.8 and q['rlo']>.7)
        rows.append(q)
    csv(pd.DataFrame(rows),b/'test2-means.csv')
    rows=[]
    for (d,reps,k),s in v.groupby(['d','reps','k']):
        for left,right in [('off','prior'),('self','zero'),('self','same')]:
            if left not in s.arm.values:continue
            for metric in ['joint','protect','spill']:
                h=s.pivot(index='seed',columns='arm',values=metric)
                delta=h[left]-h[right]
                rows.append([d,reps,k,left,right,metric,delta.mean(),*ci(W,delta)])
    csv(pd.DataFrame(rows,columns='d reps k left right metric gain lo hi'.split()),b/'test2-effects.csv')
    p=v.query('reps==32 and k==6')
    csv(p.pivot(index=['seed','d'],columns='arm',values='joint').reset_index(),b/'test2-primary.csv')
    for (d,arm),s in x.query('reps==32 and k==6').groupby(['d','arm']):
        print('d',d,arm,'ever 3 pulses at a frame, ever >1 in snapshots, ever >1 on writes, 3 at pre, any correct topology, joint',
              *[int(u.groupby(s.seed).max().sum()) for u in (s.splits>0,s.seen>1,s.writes>1,s.p3,s.recover)],
              int(s.groupby('seed').ok.min().sum()))
    digest(b,['test2-dev.csv','test2.csv','test2-means.csv','test2-primary.csv','test2-effects.csv'])
if __name__=='__main__':main(Path(sys.argv[1]))
