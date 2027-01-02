from future_stats import Path,sys,pd,np,weights,interval,ci,digest,csv,check
def main(out):
    z=check(out,'time-',168,85001)
    assert not z.duplicated(['seed','mix','d','arm']).any()
    assert (z.keep+z.spill<=24).all() and (z.ok<=z.own).all()
    assert (z.ok<=3*z.pre).all() and (z.graph<=z.sep).all()
    z['joint']=(z.sep==12)&(z.graph==12)&(z['switch']==12)&(z.ok==36)
    W=weights(20270131)
    rows=[];contrasts=[]
    for (d,mix,arm),v in z.groupby(['d','mix','arm']):
        assert len(v)==256
        t=dict(d=d,mix=mix,arm=arm,N=int(v.joint.sum()))
        t['lo'],t['hi']=interval(t['N']/256)
        t['passed']=int(t['N']/256>=.8 and t['lo']>.7)
        for j in ('pre','sep','graph','switch','ok','after','final','canon'):
            n=12 if j in ('pre','sep','graph','switch') else 36
            t[j]=int((v[j]==n).sum())
            t[j+'Rate']=v[j].mean()/n
        t['ctrl']=v.ctrl.sum();t['own']=v.own.mean()/36
        for j in ('peer','keep','spill'):t[j]=v[j].mean()/24
        for j in ('direct','other','events'):t[j]=v[j].mean()
        rows.append(t)
    s=pd.DataFrame(rows)
    csv(s,out/'time-means.csv')
    for (d,mix),x in z.groupby(['d','mix']):
        for metric in ('joint','graph','sep','ok','direct'):
            q=x.pivot(index='seed',columns='arm',values=metric)
            if metric in ('graph','sep','ok'):q=q.eq(36 if metric=='ok' else 12)
            q=q.astype(float)
            for p,c in [('grid','iid'),('grid','clock'),('g4','g08'),('i4','i08'),('h1','h02'),('h1','h2'),('iid','frozen'),('iid','off'),('iid','lag')]:
                diff=q[p]-q[c]
                contrasts.append([d,mix,metric,p,c,diff.mean(),*ci(W,diff)])
    csv(pd.DataFrame(contrasts,columns='d mix metric x y diff lo hi'.split()),out/'time-effects.csv')
    q=z.pivot(index=['seed','d','mix'],columns='arm',values='joint').astype(int)
    # Bit j (least significant first) follows the lexicographic column list.
    print('bits',','.join(q.columns))
    csv(pd.Series(
        q.to_numpy()@(1<<np.arange(len(q.columns))),index=q.index,name='bits').reset_index(),out/'time-flags.csv')
    r=s[s.arm.isin(['iid','burst','skew','mix','clock','g08','i08','m08','h02'])]
    print('robust strata',r.passed.sum(),'/',len(r),'max N',r.N.max())
    a=s[s.mix.isin(['noBB','noAA'])]
    print('pre sep h1 minimum',a[a.arm=='h1'].sep.min(),'h2 maximum',a[a.arm=='h2'].sep.max())
    print('grid N',s[s.arm=='grid'].N.tolist())
    digest(out,['time-'+n+'.csv' for n in ['dev','test','means','effects','flags']])
if __name__=='__main__':main(Path(sys.argv[1]))
