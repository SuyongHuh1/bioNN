import numpy as np,pandas as pd
from collect import jobs
cells=pd.read_csv('cells.csv',dtype={'table':str})
scores=pd.read_csv('scores.csv',dtype=str,keep_default_na=False)
assert list(scores.iloc[:,:4].itertuples(index=False,name=None))==jobs
assert scores.burst.eq('0').all() and len(cells)==6144
out=[]
for seed,table,task,rho,f,r,_ in scores.itertuples(index=False,name=None):
    x=cells[(cells.seed==int(seed))&(cells.task==task)&(cells.rho==float(rho))].copy()
    assert x.table.eq(table).all() and list(x.cell)==list(range(384,480))
    assert len(f)==80 and len(r)==80*(task=='O') and set(f+r)<=set('10ts')
    d=(x.F-x.R)/(x.F+x.R)
    mid=(x.F60-x.R60)/(x.F60+x.R60)
    assert d.notna().all() and mid.notna().all()
    def contrast(v):
        a=[]
        for j in [0,48]:
            ix=d.iloc[j:j+48].sort_values(kind='stable').index
            a.append(v.loc[ix[-12:]].mean()-v.loc[ix[:12]].mean())
        return np.mean(a)
    u=dict(seed=seed,model=task+rho,acc=100*(f+r).count('1')/len(f+r),silent=100*(f+r).count('s')/len(f+r),
           wrong=100*(f+r).count('0')/len(f+r),fwd=1.25*f.count('1'),
           Fdom=100*(d>.5).mean(),Rdom=100*(d<-.5).mean(),mixed=100*(abs(d)<=.5).mean(),
           stability=d.corr(mid),meanF=x.F.mean(),meanR=x.R.mean())
    if r:
        u.update(rev=1.25*r.count('1'),both=1.25*sum(i==j=='1' for i,j in zip(f,r)),
                 margin=contrast((x.fown-x.fother)-(x.rown-x.rother)),
                 spike=100*contrast((x.fhit-x.fmiss)-(x.rhit-x.rmiss)),
                 mf=contrast(x.fown-x.fother),mr=contrast(x.rown-x.rother),
                 hf=100*contrast(x.fhit-x.fmiss),hr=100*contrast(x.rhit-x.rmiss))
    dirs='fr' if r else 'f'
    for k in ['early','teach','late','own','other','hit','miss']:
        u[k]=np.mean([x[q+k].mean() for q in dirs])/(160 if k in ['early','teach','late'] else 1)
    for j,k in enumerate(['same','opposite']):
        u[k]=100*np.mean([x[q+'delta'+str(j)].sum()/x[q+'pre'+str(j)].sum() for q in dirs])
    out.append(u)
df=pd.DataFrame(out)
df.to_csv('cases.csv',index=False,float_format='%.9g')
print(df.groupby('model',sort=False).mean(numeric_only=True).T.round(5).to_string())
for model,key,sign,limit in [('F1','Fdom',1,75),('O1','mixed',1,75),('O1','margin',1,.05),('O0.5','spike',1,2),('O1','opposite',-1,2)]:
    v=sign*df[df.model==model][key]
    low,high=v.mean()-4.5*v.sem(),v.mean()+4.5*v.sem()
    print(model,key,limit,round(v.mean(),5),round(low,5),round(high,5),'지지' if low>limit else '기각' if high<limit else '미결')
