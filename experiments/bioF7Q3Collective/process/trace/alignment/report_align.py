from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'irregular'))
from future_stats import check,pd,np,weights,interval,ci,digest,csv
group=['d','mix','env','gap']
primary="d==0 and mix=='noBB' and gap==-1 and env=='iid'"
def ratio(n,d):
    return n/d if d else np.nan
def timing(z,out,W):
    # Timing scores are calculated within each seed before bootstrap.
    assert (z.hit<=z.pos).all() and (z.confirm<=z.evidence).all()
    assert (z.high<=z.hit).all()
    for suff in 'NYRB':
        for parts in [['z0','z1','z2'],['weak','strong'],['noK','h0','h1']]:
            assert (sum(z[p+suff] for p in parts)==z['all'+suff]).all()
    for a,b in [('grid','clock'),('iid','both')]:
        cols=['allN','allR','z0N','z1N','z2N','weakN','strongN','noKN','count']
        idx=['d','mix','gap','seed']
        f=z[z.env==a].set_index(idx).sort_index()
        h=z[z.env==b].set_index(idx).sort_index()
        pd.testing.assert_frame_equal(f[cols],h[cols])
    print('identical physical streams verified',len(z[z.env.isin(['clock','both'])]))
    rows=[];cal=[]
    for key,v in z.groupby(group):
        v=v.sort_values('seed');assert len(v)==256
        s=dict(zip(group,key))
        true=v[['z0Y','z1Y','z2Y']].to_numpy(float)
        n=v[['z0N','z1N','z2N']].to_numpy(float);false=n-true
        denom=true.sum(1)*false.sum(1);ok=denom>0
        num=(true*(false.cumsum(1)-.5*false)).sum(1)
        a=num[ok]/denom[ok]
        s['eligible']=len(a)
        if len(a):
            s['auc']=a.mean()
            if len(a)==256:s['lo'],s['hi']=ci(W,a)
            else:
                r=np.random.default_rng(20270206).integers(len(a),size=(10000,len(a)))
                s['lo'],s['hi']=np.quantile(a[r].mean(1),[.025,.975])
        p=np.arange(3)/3
        s['brier']=ratio((true*(1-p)**2+false*p**2).sum(),n.sum())
        for j in ('all','z0','z1','z2','weak','strong','noK','h0','h1'):
            k,y,r,b=[v[j+c].sum() for c in 'NYRB']
            cal.append([*key,j,k,y,r,b,ratio(y,k),ratio(r,k),ratio(b,k)])
        t=v.sum(numeric_only=True)
        for name in ['allN','allY','allR','allB','pos','hit','confirm','valid','evidence','changes']:
            s[name]=int(t[name])
        for name,a1,b1 in [('prevalence','allY','allN'),('clean','allR','allN'),
            ('overlap','allB','allN'),('recall','hit','pos'),('highRecall','high','pos'),
            ('precision','z2Y','z2N'),('thirdClean','confirm','evidence')]:
            s[name]=ratio(t[a1],t[b1])
        rows.append(s)
    t=pd.DataFrame(rows);csv(t,out/'time.csv')
    csv(pd.DataFrame(cal,columns=group+['bin','N','truth','route','both','precision','clean','overlap']),out/'bins.csv')
    print('main AUROC lower > 0.5',bool(t.query(primary).lo.iloc[0]>.5))
    csv(z.query(primary),out/'time-primary.csv')
def training(z,out,W):
    z=z.copy()
    assert (z.graph<=z.sep).all() and (z.ok<=3*z.pre).all() and (z.ok<=z.own).all()
    assert (z.keep+z.spill<=24).all() and (z.near<=2*z.sep).all() and (z.far<=z.sep).all()
    assert (z[z.kind=='off'].writes==0).all()
    z['joint']=((z.sep==12)&(z.graph==12)&(z['switch']==12)&(z.ok==36)).astype(int)
    z['select']=(z.near-2*z.far)/24
    z['result']=z.ok/36
    z['spillRate']=z.spill/24
    z['adds']=z.writes/(1539*12)
    z['some']=z['any']/12;z['allSix']=z.links/72
    rows=[];diff=[];null=[]
    for key,v in z[z.noise==0].groupby(group):
        s=dict(zip(group,key))
        w=v.pivot(index='seed',columns='kind',values=['joint','select','result','spillRate','sep'])
        assert len(w)==256 and not w.isna().any().any()
        assert w.sep.nunique(axis=1).eq(1).all()
        for k,f in v.groupby('kind'):
            rec=dict(s,kind=k,N=f.joint.sum())
            rec['lo'],rec['hi']=interval(f.joint.mean())
            rec['passed']=int(rec['N']>=205 and rec['lo']>.7)
            for col in ['ctrl','pre','sep','graph','switch','ok','after','final','own','peer','spill','keep','near','far']:
                n=1 if col=='ctrl' else 12 if col in ('pre','sep','graph','switch','far') else 24 if col in ('peer','spill','keep','near') else 36
                rec[col]=f[col].mean()/n
                if col in ('sep','graph','ok','final'):rec[col+'N']=int(f[col].eq(n).sum())
            rec['select']=f['select'].mean();rec['adds']=f.adds.mean()
            rows.append(rec)
        for k in w.joint.columns:
            if k=='phase':continue
            x,y=('phase',k) if k in ['tag','off'] else (k,'phase')
            rec=dict(s,model=x,control=y)
            for m in ('joint','select','result','spillRate'):
                u=w[m][x]-w[m][y];rec[m]=u.mean();rec[m+'L'],rec[m+'H']=ci(W,u)
            rec['improved']=int(rec['selectL']>0 and rec['resultL']>0)
            diff.append(rec)
    for (env,k),v in z[z.noise==1].groupby(['env','kind']):
        assert len(v)==256
        rec=dict(env=env,kind=k)
        for col in ['some','allSix','adds']:
            rec[col]=v[col].mean();rec[col+'L'],rec[col+'H']=ci(W,v[col])
        null.append(rec)
    a=pd.DataFrame(rows);e=pd.DataFrame(diff)
    csv(a,out/'means.csv');csv(e,out/'effects.csv')
    csv(pd.DataFrame(null),out/'null.csv')
    q=z.query(primary+' and noise==0')
    sel=q.pivot(index='seed',columns='kind',values=['joint','near','far','ok','spill'])
    sel.columns=['-'.join(c) for c in sel.columns]
    csv(sel.reset_index(),out/'primary.csv')
    print('primary phase improves on tag',int(e.query(primary+" and control=='tag'").improved.iloc[0]))
    print('absolute passes by model (different strata)')
    for k,g in a.groupby('kind'):print(k,g.passed.sum(),len(g))
    # Both participants of each physical boundary contrast see the same visit schedule.
    carry=[]
    x=z.query("d==0 and mix=='noBB' and noise==0 and env in ['grid','iid','clock','both']")
    for (env,k),g in x.groupby(['env','kind']):
        for gap in (4,-2):
            s=dict(env=env,kind=k,gap=gap)
            for m in ('joint','select','result','spillRate'):
                t=g.pivot(index='seed',columns='gap',values=m)
                d=t[gap]-t[-1];s[m]=d.mean();s[m+'L'],s[m+'H']=ci(W,d)
            carry.append(s)
    csv(pd.DataFrame(carry),out/'carry.csv')
def main(out):
    W=weights(20270206)
    a=check(out,'time-',44,92001);b=check(out,'',200,92001)
    assert not a.duplicated(group+['seed']).any()
    assert not b.duplicated(group+['seed','kind','noise']).any()
    timing(a,out,W);training(b,out,W)
    digest(out,[n+'.csv' for n in 'time-dev time-test dev test time bins time-primary means effects null primary carry'.split()])
if __name__=='__main__':main(Path(sys.argv[1]))
