import sys
from pathlib import Path
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'selective'))
from stats import weights, wilson, csv, digest

def report(g,keys,out,prefix,cols,pick):
    w=weights(20270121)
    R=[]
    for key,z in g.groupby(keys):
        z=z.sort_values('seed')
        assert z.seed.nunique()==len(z)==256
        m=z[cols].mean().to_dict()
        m['passCount']=z.joint.sum()
        m['lo']=max(0,wilson(m['joint']))
        m['hi']=min(1,1-wilson(1-m['joint']))
        m['diffLo'],m['diffHi']=np.quantile(w@z['diff'].to_numpy(),[.025,.975])
        m['pass']=int(m['joint']>=.8 and m['lo']>.70 and m['diffLo']>0)
        R.append(dict(zip(keys,key))|m)
    csv(pd.DataFrame(R),out/(prefix+'means.csv'))
    csv(g.query(pick),out/(prefix+'primary.csv'))
def main(out):
    for file,start,n in [('dev',74001,4),('test',74101,256)]:
        x=pd.read_csv(out/(file+'.csv'))
        assert len(x)==768*n and x.seed.unique().tolist()==list(range(start,start+n))
        assert np.isfinite(x.select_dtypes('number')).all().all()
        assert x.err.max()<1e-5
        assert not x.duplicated(['seed','d','arm','mode','suffix','k','a','dep']).any()
        print(file,'max abs error, fixed features',x.err.max())
    keys=['arm','d','mode','suffix','k']
    x['ok']=x.ctrl*x.pre*x.A*np.where(x.dep,x.B,x.old)
    v=x.pivot(index=keys+['seed','a'],columns='dep')
    cols=['ctrl','pre','A','Bplus','Bzero','hold','plusOK','zeroOK','diff','mPreDiff','mPostDiff','q','joint']
    z=pd.DataFrame(dict(ctrl=v.ctrl[1],pre=(v.pre[0]+v.pre[1])/2,A=(v.A[0]+v.A[1])/2,
                        Bplus=v.B[1],Bzero=v.B[0],hold=v.old[0],plusOK=v.ok[1],zeroOK=v.ok[0],
                        diff=v.B[1]-v.B[0],mPreDiff=v.mb[1]-v.mb[0],mPostDiff=v.post[1]-v.post[0],
                        q=v.q[1],joint=v.ok[1]*v.ok[0]))
    z=z.groupby(level=keys+['seed']).agg({c:('min' if c=='joint' else 'mean') for c in cols}).reset_index()
    report(z,keys,out,'',cols,'arm=="L" and mode in ["E2","Q22"] and suffix==32 and k==6')
    digest(out,['dev.csv','test.csv','means.csv','primary.csv'])
if __name__=='__main__':main(Path(sys.argv[1]))
