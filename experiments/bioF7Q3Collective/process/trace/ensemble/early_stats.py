from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'overlap'))
from stats_overlap import interval,ci,weights,csv,digest,np,pd

def tables(z,out,prefix,rng):
    w=weights(rng)
    keys=['d','arm','chain','k']
    rows=[]
    for key,x in z.groupby(keys):
        assert len(x)==x.seed.nunique()==256
        x=x.sort_values('seed')
        q=dict(zip(keys,key))
        for a in ['ctrl','pre','top','learn','ok','stable']:q[a]=x[a].mean()/36
        for a in ['peer','spill','keep']:q[a]=x[a].mean()/24
        q['N']=x.ok.eq(36).sum()
        q['recover']=x.top.eq(36).sum()
        q['lo'],q['hi']=interval(q['N']/256)
        q['rlo'],q['rhi']=interval(q['recover']/256)
        q['dl'],q['dh']=ci(w,(x.peer-x.spill)/24)
        q['behavior']=int(q['N']/256>=.8 and q['lo']>.70 and q['dl']>0)
        q['group']=int(q['recover']/256>=.8 and q['rlo']>.70)
        q['invarianceMax']=x.rangeGap.max()
        q['orderSuccessMax']=x.ok.max()
        q['separated']=x.p.eq(3).sum()
        rows.append(q)
    csv(pd.DataFrame(rows),out/(prefix+'means.csv'))
    p=z.query('k==6 and chain==1')
    csv(p.pivot(index=['seed','d'],columns='arm',values='ok').reset_index(),out/(prefix+'primary.csv'))

def main(out):
    for f,n,start in [('dev',4,80001),('test',256,80101)]:
        z=pd.read_csv(out/(f+'.csv'))
        assert len(z)==n*120 and z.seed.unique().tolist()==list(range(start,start+n))
        assert not z.duplicated(['seed','d','arm','chain','k']).any()
        assert np.isfinite(z.select_dtypes('number')).all().all()
        fixed=z[z.arm.isin(['early','late','erase','tied'])]
        print(f,'fixed max range and individual count',fixed.rangeGap.max(),fixed.ok.max())
        assert fixed.rangeGap.max()<1e-5 and fixed.ok.max()<=24
        assert z[z.arm=='erase'].writeDist.max()==0
        assert (z.peer<=24).all() and (z.spill+z.keep<=24).all()
    tables(z,out,'',20270126)
    a=z.query('k==6 and chain==1')
    cols=['dz','df','small','maxRF','maxBF','maxCurrent','span','Fstates','ties','p','patterns','writeDist']
    rows=[]
    for key,x in a.groupby(['d','arm']):
        row=dict(zip(['d','arm'],key))
        for c in cols:row[c+'Mean']=x[c].mean()
        row.update(fireCount=(x.maxCurrent!=0).sum(),distinct=(x.writeDist>0).sum(),
                   three=(x.p==3).sum(),minSigma=x.small.min(),tiesAny=(x.ties>0).sum())
        rows.append(row)
    csv(pd.DataFrame(rows),out/'contact.csv')
    y=z.query('arm=="bank" and chain==1')
    csv(y.pivot(index=['seed','d','p','ties'],columns='k',values='ok').reset_index(),out/'bank.csv')
    for d in [0,1]:
        print('d',d,'paired 2-step chain joint by separated or not')
        print(y.query('d==@d and k==2').groupby('p').ok.agg(['size',lambda x:(x==36).sum()]).to_string())
    digest(out,['dev.csv','test.csv','means.csv','primary.csv','contact.csv','bank.csv'])
if __name__=='__main__':main(Path(sys.argv[1]))
