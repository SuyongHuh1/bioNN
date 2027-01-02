from future_stats import Path,sys,pd,np,interval,csv,digest,check
def main(out):
    a=check(out,'bound-',7,87001)
    b=check(out,'margin-',6,87001)
    assert not a.duplicated(['arm','seed']).any()
    assert not b.duplicated(['d','h','seed']).any()
    assert a.err.max()<1e-3 and a['diff'].sum()==0
    print('error max',a.err.max(),'sign differences',a['diff'].sum())
    rows=[]
    for key,x in a.groupby('arm'):
        r=dict(arm=key)
        for name in ['base','theta','bias','both']:
            r[name]=x[name].sum()
            r[name+'Lo'],r[name+'Hi']=interval(x[name].mean())
        r['medianMargin']=x.margin.median()
        rows.append(r)
        print(key,'base / both',r['base'],r['both'])
    csv(pd.DataFrame(rows),out/'bound-means.csv')
    csv(a[['seed','arm','base','theta','bias','both','margin']],out/'bound-seeds.csv')
    rows=[]
    for (d,h),x in b.groupby(['d','h']):
        r=dict(d=d,h=h,control=x.ok.sum())
        for name in ['z','J','q6','q8','q10','q12']:
            r[name]=(x[name]>0).sum()
            r[name+'Lo'],r[name+'Hi']=interval(r[name]/256)
        for name in ['z','J','mAA','mBB','mAB','mBA']:
            r[name+'Median']=x[name].median()
            r[name+'Fifth']=x[name].quantile(.05)
        for name in ['nAA','nBB','nAB','nBA']:
            r[name]=(x[name]==3).sum()
        rows.append(r)
        print('d/h',d,h,'four distinct J',r['J'],'pass',r['J']>=.95*256)
    csv(pd.DataFrame(rows),out/'margin-means.csv')
    digest(out,['bound-dev.csv','bound-test.csv','margin-dev.csv','margin-test.csv','bound-means.csv','bound-seeds.csv','margin-means.csv'])
if __name__=='__main__':main(Path(sys.argv[1]))
