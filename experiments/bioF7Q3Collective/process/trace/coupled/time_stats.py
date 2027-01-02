from report import Path,sys,pd,np,weights,interval,ci,digest,csv,derive,check
def main(out):
    z=derive(check(out,'tm-',36,91001))
    W=weights(20270205)
    rows=[];comp=[]
    for env,v in z.groupby('env'):
        tab=v.set_index(['kind','seed']).sort_index()
        pd.testing.assert_frame_equal(tab.loc['pulse'],tab.loc['traceExact'],check_exact=True)
        for k,t in v.groupby('kind'):
            if k in ('strat','shuffle'):
                assert tab.loc['pulse','passes'].equals(tab.loc[k,'passes'])
            r=dict(env=env,kind=k,N=t.joint.sum())
            r['lo'],r['hi']=interval(t.joint.mean())
            r['threshold']=int(r['N']>=205 and r['lo']>.7)
            for m in ['pre','sep','graph','switch','ok','after','final','own','peer','spill','keep','near','far']:
                n=12 if m in ['pre','sep','graph','switch','far'] else 24 if m in ['peer','spill','keep','near'] else 36
                r[m]=t[m].mean()/n
            for m in ('select','passRate','addPerVisit'):r[m]=t[m].mean()
            rows.append(r)
        for x,y in [('pulse',k) for k in ('strat','shuffle','tag','adj','wide')]+[('tag','tag1'),('tag','tagWide')]:
            s=dict(env=env,model=x,control=y)
            for m in ('joint','select','result'):
                diff=tab.loc[x,m]-tab.loc[y,m]
                s[m]=diff.mean()
                s[m+'L'],s[m+'H']=ci(W,diff)
            comp.append(s)
    a=pd.DataFrame(rows);e=pd.DataFrame(comp)
    csv(a,out/'tm-means.csv');csv(e,out/'tm-effects.csv')
    print('traceExact and count matches',256*4)
    u=e.query("control=='strat'").set_index('env')
    print('passes vs strat',(u.selectL.gt(0)&u.resultL.gt(0)).to_dict())
    digest(out,['tm-'+x+'.csv' for x in ['dev','test','means','effects']])
if __name__=='__main__':main(Path(sys.argv[1]))
