from first import *
def main(out):
    keys=['d','n','high','mix','mode']
    ix=keys+['seed']
    for file,start,n in [('dev',76001,4),('test',76101,256)]:
        x=pd.read_csv(out/('rate-'+file+'.csv'))
        assert len(x)==512*n and x.seed.unique().tolist()==list(range(start,start+n))
        assert np.isfinite(x.select_dtypes('number')).all().all()
        assert not x.duplicated(ix+['a','b','dep']).any()
        print(file,'max geometry residual',x.residual.max(),'gate changes in rows',x.flip.sum())
    x['ok']=x.ctrl*x.pre*x.A*np.where(x.dep,x.B,x.old)
    x['separate']=(x.distinct==x.n).astype(int)
    x['onlyG']=x.pre*x.A*np.where(x.dep,x.B,x.old)
    z=x.groupby(ix)[['ctrl','separate','pre','A','flip','midpoint','small']].mean()
    for dep,name in [(1,'plus'),(0,'zero')]:
        y=x[x.dep==dep].groupby(ix)
        assert (y.size()==np.where(y.size().index.get_level_values('n')==3,6,2)).all()
        for k in ['B','old','open','q6','ok']:z[name+k]=y[k].mean()
    z['diff']=z.plusB-z.zeroB
    z['Gjoint']=x.groupby(ix).onlyG.min()
    z['joint']=x.groupby(ix).ok.min()
    assert z.notna().all().all()
    s=z.reset_index()
    W=weights(20270123)
    effects=[]
    for (d,n,h),v in s.groupby(['d','n','high']):
        a=v.pivot(index='seed',columns=['mix','mode'],values='joint')
        for k in [(0,'adapt'),(1,'lag'),(1,'mid'),(1,'fixed')]:
            diff=a[1,'adapt']-a[k]
            lo,hi=np.quantile(W@diff.to_numpy(),[.025,.975])
            effects.append([d,n,h,*k,diff.mean(),lo,hi,int((diff>0).sum()),int((diff<0).sum())])
    fx=pd.DataFrame(effects,columns=['d','n','high','mix','vs','gain','low','hi','win','loss'])
    csv(fx,out/'rate-effects.csv')
    report(s,keys,out,'rate-',list(z.columns),'mix==1 and mode=="adapt"')
    primary=s.query('mix==1 and mode=="adapt"')
    csv(primary[['seed','d','n','high','ctrl','pre','A','plusB','zeroold','joint']],out/'rate-primary.csv')
    u=pd.read_csv(out/'rate-means.csv')
    for _,row in u.query('mix==1 and mode=="adapt"').iterrows():
        v=fx[(fx.d==row.d)&(fx.n==row.n)&(fx.high==row.high)]
        relevant=(v.vs=='lag')|((row.n==3)&(v.vs=='adapt'))|((row.high==1)&(v.vs=='fixed'))
        print('d n high',int(row.d),int(row.n),int(row.high),'support',bool(row['pass'] and v.loc[relevant,'low'].min()>0))
    for (mix,mode),g in s.groupby(['mix','mode']):
        p=g.groupby('seed').joint.min().mean()
        print('all eight',mix,mode,round(p*256),wilson(p),min(1,1-wilson(1-p)))
    digest(out,['rate-'+n+'.csv' for n in ('dev','test','means','primary','effects')])
if __name__=='__main__':main(Path(sys.argv[1]))
