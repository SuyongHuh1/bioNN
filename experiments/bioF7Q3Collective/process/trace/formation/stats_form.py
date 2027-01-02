from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ensemble'))
from early_stats import weights,interval,ci,csv,digest,np,pd

def load(out):
    for f,n,seed in [('dev',4,82001),('test',256,82101)]:
        z=pd.read_csv(out/(f+'.csv'))
        assert z.seed.unique().tolist()==list(range(seed,seed+n)) and len(z)==54*n
        assert not z.duplicated(['seed','arm','d','k']).any()
        assert np.isfinite(z.select_dtypes('number')).all().all()
        assert (z.verify==12).all() and (z.keep+z.spill<=24).all()
        assert (z.ok<=z.pre).all() and (z.ok<=z.own).all()
        assert (z.donor+z.recipient<=12).all() and (z.top<=z.sep).all()
        print(f,'max linear relation error',z.identity.max())
    return z

def main(out):
    z=load(out)
    z['joint']=(z.sep==36)&(z.top==36)&(z['switch']==12)&(z.ok==36)
    W=weights(20270128)
    rows=[]
    for (d,a,k),x in z.groupby(['d','arm','k']):
        assert len(x)==256
        rec=dict(d=d,arm=a,k=k)
        for i in ['ctrl','pre','sep','top','switch','own','ok','stay','donor','recipient']:
            n=1 if i=='ctrl' else 12 if i in ('switch','donor','recipient') else 36
            rec[i]=sum(x[i]==n)
            rec[i+'Rate']=x[i].mean()/n
        for i in ['peer','spill','keep']:rec[i]=x[i].mean()/24
        rec['N']=x.joint.sum()
        rec['lo'],rec['hi']=interval(x.joint.mean())
        rec['dl'],rec['dh']=ci(W,(x.donor-x.recipient)/12)
        rec['fastMin']=x.fast.min()
        rec['slowMin']=x.slow.min()
        rows.append(rec)
    s=pd.DataFrame(rows)
    csv(s,out/'means.csv')
    trial=z.query('k==6')
    q=trial.query('arm=="live"').copy()
    csv(q[['seed','d','ctrl','pre','sep','top','switch','own','peer','spill','keep','ok','joint','donor','recipient','cases','hits','AB','BA','AA','k16','k17','fast','slow']],out/'live.csv')
    csv(trial.pivot(index=['seed','d'],columns='arm',values='joint').astype(int).reset_index(),out/'paired.csv')
    rows=[]
    for d in (0,1):
        xx=z.query('d==@d')
        t=xx.pivot(index='seed',columns=['arm','k'],values='joint').astype(int)
        prim=s.query("arm=='live' and k==6 and d==@d").iloc[0]
        low=[]
        for a in ['zero','bank','single','off','lag','cold','equal','frozen','live']:
            j=24 if a=='live' else 6
            diff=t['live',6]-t[a,j]
            lo,hi=ci(W,diff)
            if a in ('zero','bank','single','off','lag'):low.append(lo)
            rows.append([d,'live6',a+str(j),diff.mean(),lo,hi,sum(diff>0),sum(diff<0)])
        diff=t['frozen',24]-t['live',24]
        lo,hi=ci(W,diff)
        rows.append([d,'frozen24','live24',diff.mean(),lo,hi,sum(diff>0),sum(diff<0)])
        u=q.query('d==@d')
        print('d',d,'N',prim.N,'min paired lower',min(low),'primary pass',bool(prim.N/256>=.8 and prim.lo>.70 and min(low)>0))
        cols=['cases','hits','AB','BA','AA']+['k'+str(j) for j in range(14,20)]
        print('crossing counts',u[cols].sum().to_dict())
        print('time pass',bool(u.cases.sum()>0 and u.hits.sum()>=.99*u.cases.sum() and diff.mean()>0 and t['live',6].sum()>t['live',24].sum()))
        print('donor vs recipient',u.donor.sum(),u.recipient.sum(),'of',len(u)*12)
    csv(pd.DataFrame(rows,columns='d x y gain lo hi wins losses'.split()),out/'effects.csv')
    digest(out,['dev.csv','test.csv','means.csv','live.csv','paired.csv','effects.csv'])
if __name__=='__main__':main(Path(sys.argv[1]))
