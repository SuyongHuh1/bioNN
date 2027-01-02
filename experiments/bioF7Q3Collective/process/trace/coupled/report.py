from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'irregular'))
from future_stats import check,pd,np,weights,interval,ci,digest,csv
keys=['d','mix','env','given']
def derive(z):
    assert np.isfinite(z.select_dtypes('number')).all().all()
    assert not z.duplicated(keys+['noise','kind','seed']).any()
    assert (z.graph<=z.sep).all() and (z.ok<=3*z.pre).all() and (z.ok<=z.own).all()
    assert (z.keep+z.spill<=24).all() and (z.near<=2*z.sep).all() and (z.far<=z.sep).all()
    z=z.copy()
    z['joint']=((z.sep==12)&(z.graph==12)&(z['switch']==12)&(z.ok==36)).astype(int)
    z['select']=(z.near-2*z.far)/24
    z['result']=z.ok/36
    z['anyOpen']=z['any']/12
    z['allSix']=z.links/72
    z['passRate']=z.passes/(12*1539)
    z['meanAbs']=z.absWrite/(12*1539)
    z['addPerVisit']=z.updates/(12*1539)
    z['triesPerVisit']=z.tries/(12*1539)
    return z
def main(out):
    z=derive(check(out,'',203,88001))
    main=z[z.noise==0].copy();ctrl=z[z.noise==1]
    W=weights(20270202)
    rows=[];diff=[];null=[]
    for key,v in main.groupby(keys):
        tab=v.pivot(index='seed',columns='kind',values=['joint','select','result'])
        assert len(tab)==256 and not tab.isna().any().any()
        s=dict(zip(keys,key))
        for k,f in v.groupby('kind'):
            rec=dict(s,kind=k,N=f.joint.sum())
            rec['lo'],rec['hi']=interval(f.joint.mean())
            rec['threshold']=int(rec['N']>=205 and rec['lo']>.7)
            for col in ['ctrl','pre','sep','graph','switch','ok','after','final','own','peer','spill','keep','near','far']:
                n=1 if col=='ctrl' else 12 if col in ('pre','sep','graph','switch','far') else 24 if col in ('peer','spill','keep','near') else 36
                rec[col]=f[col].mean()/n
                if col in ('sep','graph','ok','final'):rec[col+'N']=f[col].eq(n).sum()
            for col in ['select','passRate','meanAbs','addPerVisit','triesPerVisit']:rec[col]=f[col].mean()
            if k in ('off','adapt'):rec['addPerVisit']=rec['triesPerVisit']=np.nan
            rows.append(rec)
        for k in tab.joint.columns:
            if k=='pulse':continue
            rec=dict(s,control=k)
            for col in ['joint','select','result']:
                x=tab[col].pulse-tab[col][k]
                rec[col]=x.mean();rec[col+'L'],rec[col+'H']=ci(W,x)
            diff.append(rec)
    for (env,k),v in ctrl.groupby(['env','kind']):
        assert len(v)==256
        rec=dict(env=env,kind=k)
        for col in ['anyOpen','allSix','passRate']:
            rec[col]=v[col].mean();rec[col+'L'],rec[col+'H']=ci(W,v[col])
        rec['seedsAny']=int((v['any']>0).sum())
        null.append(rec)
    a=pd.DataFrame(rows);e=pd.DataFrame(diff)
    csv(a,out/'means.csv');csv(e,out/'effects.csv')
    csv(pd.DataFrame(null),out/'null.csv')
    q=main.query("d==0 and mix=='noBB' and given==0 and env=='iid'")
    cols=['joint','near','far','ok','peer','spill']
    sel=q.pivot(index='seed',columns='kind',values=cols)
    sel.columns=['-'.join(c) for c in sel.columns]
    csv(sel.reset_index(),out/'primary.csv')
    eligible=a.query("kind=='pulse' and given==0").merge(e.query("control=='adapt'"),on=keys)
    print('pulse passes per env, absolute / also beats adapt')
    for env,v in eligible.groupby('env'):
        print(env,v.threshold.sum(),((v.threshold==1)&(v.jointL>0)).sum(),len(v))
    a0=e.query("d==0 and mix=='noBB' and given==0 and env=='iid'").set_index('control')
    gains=((a0.selectL>0)&(a0.resultL>0))
    print('partial',bool(gains[['off','invert','adapt']].all()),'additional',bool(gains['tag']))
    digest(out,['dev.csv','test.csv','means.csv','effects.csv','null.csv','primary.csv'])
if __name__=='__main__':main(Path(sys.argv[1]))
