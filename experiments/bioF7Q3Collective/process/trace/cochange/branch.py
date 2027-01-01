from first import *
def main(out):
    for file,start,n in [('dev',75001,4),('test',75101,256)]:
        x=pd.read_csv(out/('branch-'+file+'.csv'))
        assert len(x)==336*n and x.seed.unique().tolist()==list(range(start,start+n))
        assert np.isfinite(x.select_dtypes('number')).all().all()
        assert not x.duplicated(['seed','d','arm','task','mode','a','b','dep']).any()
        assert (x.query('mode!="cut" and mode!="reset"').eval('ready==pre')).all()
        print(file,'nonconstant gates during six writes (rows)',int((x.flips>0).sum()))
    keys=['arm','d','task','mode']
    ix=keys+['seed']
    x['ok']=x.ctrl*x.pre*x.ready*x.A*np.where(x.dep,x.B,x.old)
    x['separate']=(x.distinct==np.where(x.task=='three',3,2)).astype(int)
    x['onlyG']=x.pre*x.ready*x.A*np.where(x.dep,x.B,x.old)
    x['gateFlip']=(x.flips>0).astype(int)
    z=x.groupby(ix)[['ctrl','separate','pre','ready','A','gateFlip']].mean()
    for dep,name in [(1,'plus'),(0,'zero')]:
        y=x[x.dep==dep].groupby(ix)
        assert (y.size()==np.where(y.size().index.get_level_values('task')=='three',6,2)).all()
        for k in ['B','old','open','q0','q6','ok']:z[name+k]=y[k].mean()
    z['diff']=z.plusB-z.zeroB
    z['Gjoint']=x.groupby(ix).onlyG.min()
    z['joint']=x.groupby(ix).ok.min()
    assert z.notna().all().all()
    s=z.reset_index()
    W=weights(20270122)
    effects=[]
    for (d,task),v in s.query('arm=="L" and task!="fast"').groupby(['d','task']):
        a=v.pivot(index='seed',columns='mode',values='joint')
        for m in a.columns:
            diff=a.link-a[m]
            lo,hi=np.quantile(W@diff.to_numpy(),[.025,.975])
            effects.append([d,task,m,diff.mean(),lo,hi,int((diff>0).sum()),int((diff<0).sum())])
    fx=pd.DataFrame(effects,columns=['d','task','vs','gain','low','high','win','loss'])
    csv(fx,out/'branch-effects.csv')
    report(s,keys,out,'branch-',list(z.columns),'arm=="L" and mode=="link" and task!="fast"')
    primary=s.query('arm=="L" and mode=="link" and task!="fast"')
    csv(primary[["seed","d","task","ctrl","separate","pre","A","plusB","zeroold","joint"]],out/"branch-primary.csv")
    u=pd.read_csv(out/'branch-means.csv')
    for _,row in u.query('arm=="L" and mode=="link" and task!="fast"').iterrows():
        v=fx[(fx.d==row.d)&(fx.task==row.task)&fx.vs.isin(['iso','all','lag'])]
        assert len(v)==3
        print(row.task,int(row.d),'support',bool(row['pass'] and v.low.min()>0))
    print('conditions with distinct F pulses and failures')
    for (task,d),v in s.query('arm=="L" and mode=="link"').groupby(['task','d']):
        print(task,d,'distinct',int(v.separate.sum()),'intact controls',int(v.ctrl.sum()),
              'G full with intact controls',int(v.joint.sum()),
              'G full given distinct',int((v.Gjoint*v.separate).sum()))
    digest(out,['branch-'+n+'.csv' for n in ('dev','test','means','primary','effects')])
if __name__=='__main__':main(Path(sys.argv[1]))
