import sys
from pathlib import Path
import numpy as np
import pandas as pd
from stats import weights,ci,csv,digest

out=Path(sys.argv[1]);w=weights(20270113)
keys=['arm','d','mode']
for stage,start,n in [('dev',73001,4),('test',73101,256)]:
    data=pd.read_csv(out/('return-'+stage+'.csv'))
    assert len(data)==28*n and np.isfinite(data.select_dtypes('number')).all().all()
    for key,a in data.groupby(keys):
        assert list(a.seed)==list(range(start,start+n))
    for phase in ('one1','one6','two1','two6'):
        for suf in ('RX','WX'):
            assert (data[phase+'All']==data[phase+suf]).all()
        assert not data[[phase+'RZ',phase+'WZ']].any().any()
        assert (data[phase+'All']<=data.transferAll).all()
        assert (data[phase+'All']<=data[phase+'Mean']).all()
csv(data.groupby(keys,sort=False).mean(numeric_only=True).reset_index().drop(columns='seed'),out/'return-means.csv')
groups={k:g.set_index('seed') for k,g in data.groupby(keys)}
binary='transferAll one1All one6All one6Same one6Other two1All two6All'.split()
continuous='rank rank6 change change6 one6New one6Keep one6Mean two6Mean sameMean'.split()
rows=[]
for (a,d,m),g in groups.items():
    ref=groups[(a,d,'B22')]
    assert (ref.index==g.index).all()
    for cols in [binary,continuous]:
        x=g[cols].to_numpy()
        mean,lo,hi=ci(w,x,cols==binary)
        change,dl,dh=ci(w,x-ref[cols].to_numpy())
        for i,k in enumerate(cols):
            rows.append([a,d,m,k,mean[i],lo[i],hi[i],change[i],dl[i],dh[i]])
        if m=='Q22' and cols==binary:
            for name in ['one1All','one6All','two1All','two6All']:
                j=cols.index(name)
                print(a,d,name,'pass',bool(min(lo[0],lo[j])>=.9 and dl[j]>0))
csv(pd.DataFrame(rows,columns=keys+['metric','mean','low','high','minusB22','diffLow','diffHigh']),out/'return-intervals.csv')
csv(data.query('arm=="L" and mode=="Q22"')[['seed','d']+binary+continuous+['one6WX','one6RX','one6Ties']],out/'return-primary.csv')
print('max rank',data['rank'].max(),'tie means among one6All and two6All successes:',
       (data.one6Ties*data.one6All).sum(),(data.two6Ties*data.two6All).sum())
for mode in ['Q22','B22']:
    g=data.query("arm=='L' and mode==@mode")
    print(mode,'ranks over 12 and final 6 samples',g['rank'].min(),g['rank'].max(),g.rank6.min(),g.rank6.max())
digest(out,['return-dev.csv','return-test.csv','return-means.csv','return-intervals.csv','return-primary.csv'])
