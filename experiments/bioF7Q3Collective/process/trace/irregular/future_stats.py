from pathlib import Path
import sys
from statistics import NormalDist
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'formation'))
from stats_form import weights,interval,ci,csv,digest,np,pd
def check(out,stem,rows,first):
    for f,n,start in [('dev',4,first),('test',256,first+100)]:
        z=pd.read_csv(out/(stem+f+'.csv'))
        assert len(z)==rows*n and z.seed.unique().tolist()==list(range(start,start+n))
        assert np.isfinite(z.select_dtypes('number')).all().all()
    return z
def limits(n,k):
    if not n:return None,None
    h=NormalDist().inv_cdf(.975)
    p=k/n
    return tuple((p+h*h/(2*n)+sign*h*np.sqrt(p*(1-p)/n+h*h/(4*n*n)))/(1+h*h/n) for sign in (-1,1))
def main(out):
    z=check(out,'',144,84001)
    assert not z.duplicated(['seed','d','mix','law','reps']).any()
    assert z.query("law=='idle'").eval("start==last").all()
    q=z.set_index(['d','mix','law','seed','reps']).sort_index()
    W=weights(20270130)
    rows=[];ef=[]
    for (d,mix,law),t in q.groupby(level=['d','mix','law']):
        u=t.xs(6,level='reps')
        v=t.xs(24,level='reps')
        for k,x in [(6,u),(24,v)]:
            rec=dict(d=d,mix=mix,law=law,k=k)
            elig=u.start.eq(1) if k==6 else (u.start.eq(1)&v.start.eq(0))
            passed=x['all'].eq(1) if k==6 else x['tail'].eq(128)
            n=elig.sum();win=(passed&elig).sum()
            rec.update(eligible=n,success=win,allSeeds=win/256,conditional=win/n if n else None)
            rec['low'],rec['high']=limits(n,win)
            rec['pass']=int(win/n>=.8 and rec['low']>.7) if n else None
            for key in ['sep0','start','anySep','anyOp','last','all']:rec[key]=x[key].sum()
            rec['ever']=(x['first']>0).sum()
            rec['firstMedian']=x.loc[x['first']>0,'first'].median() if rec['ever'] else None
            rec['finalWindow']=(x['tail']==128).sum()
            rec['finalSep']=(x['tailSep']==128).sum()
            rec['late']=x.late.mean()/512
            rec['lateSep']=x.lateSep.mean()/1536
            rec['fraction']=x.correctN.mean()/18432
            rec['prediction']=x.match.sum()/x.checks.sum() if x.checks.sum() else None
            rec['sq']=x.sq.mean() if law!='four' else None
            rows.append(rec)
    for (d,mix,k),t in z.groupby(['d','mix','reps']):
        for col,left,right,n in [('lateSep','lessL','lessH',1536),('sq','burst','iid',1),('late','iid','burst',512)]:
            wide=t.pivot(index='seed',columns='law',values=col)
            if col=='lateSep' and mix=='noAB':left,right=right,left
            a=(wide[left]-wide[right])/n
            ef.append([d,mix,k,col,left,right,a.mean(),*ci(W,a)])
    s=pd.DataFrame(rows)
    csv(s,out/'means.csv')
    e=pd.DataFrame(ef,columns='d mix k metric x y diff lo hi'.split())
    csv(e,out/'effects.csv')
    raw=z.query('reps==24').copy()
    raw['flag']=raw['first'].gt(0).astype(int)+2*raw['tail'].eq(128)+4*raw.anySep
    csv(raw.pivot(index=['seed','d','mix'],columns='law',values='flag').add_prefix('f_').reset_index(),out/'flags.csv')
    print('prediction minimum',s.prediction.min(),'eligible strata',s.eligible.gt(0).sum())
    print('min bias lower',e.query("metric=='lateSep' and mix in ['noBA','noAB']").lo.min())
    print('min burst variance lower',e.query("metric=='sq'").lo.min())
    print('idle spontaneous',s.query("law=='idle' and k==24").ever.sum())
    digest(out,['dev.csv','test.csv','means.csv','effects.csv','flags.csv'])
if __name__=='__main__':main(Path(sys.argv[1]))
