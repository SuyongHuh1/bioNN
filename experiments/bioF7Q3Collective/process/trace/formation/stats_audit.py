from stats_form import Path,sys,weights,interval,ci,csv,digest,np,pd
def main(out):
    for f,n,first in [('audit-dev',4,83001),('audit-test',256,83101)]:
        z=pd.read_csv(out/(f+'.csv'))
        assert z.seed.unique().tolist()==list(range(first,first+n)) and len(z)==n*10
        assert not z.duplicated(['seed','mix','d']).any()
        assert np.isfinite(z.select_dtypes('number')).all().all()
        print(f,'max prediction error',z.err.max(),'stable',z.stable.sum(),'of',24*n)
    z['joint']=(z.sep==12)&(z.graph==12)&(z['switch']==12)&(z.ok==36)
    W=weights(20270129)
    rows=[];effects=[]
    for (d,a),x in z.groupby(['d','mix']):
        assert len(x)==256
        rec=dict(d=d,mix=a)
        for i in ['ctrl','pre','sep','graph','switch','hyp','ok','joint']:
            n=1 if i in ('ctrl','joint') else 36 if i=='ok' else 12
            rec[i]=sum(x[i]==n)
        rec['lo'],rec['hi']=interval(x.joint.mean())
        if a in ('noBA','noAB'):rec['passed']=int(rec['hyp']/256>=.95 and rec['joint']/256<=.05)
        else:rec['passed']=int(rec['joint']/256>=.8 and rec['lo']>.7)
        print(d,a,'N',rec['joint'],'prediction',rec['hyp'],'pass',rec['passed'])
        rows.append(rec)
        if a=='noBB':
            loList=[]
            for method in ('reset','balanced'):
                for base in ('k24','repeat'):
                    diff=(x[method]==36).astype(int)-(x[base]==36).astype(int)
                    l,h=ci(W,diff)
                    loList.append(l)
                    effects.append([d,method,base,diff.mean(),l,h])
            c=['collision','k24','reset','balanced','repeat']
            nums=x[c].eq(36).sum()
            print('all 36',nums.to_dict(),'pair prediction',bool(nums.collision/256>=.95))
            print('restoration pass',bool(min(loList)>0 and all(nums[b]/256>=.8 and interval(nums[b]/256)[0]>.7 for b in ['balanced','reset'])))
            print('swap',x[['stable','before','donor','perfect','fitted']].sum().to_dict(),'maxerr',x.err.max(),'pass',bool(x.stable.sum()>0 and x.err.max()<1e-5))
    csv(pd.DataFrame(rows),out/'audit-means.csv')
    csv(pd.DataFrame(effects,columns='d x y diff lo hi'.split()),out/'audit-effects.csv')
    x=z.query('mix=="noBB"').copy()
    csv(x[['seed','d','collision','k24','reset','balanced','repeat','stable','before','donor','perfect','fitted','err']],out/'audit-rescue.csv')
    csv(z.pivot(index=['seed','d'],columns='mix',values='joint').astype(int).reset_index(),out/'audit-paired.csv')
    digest(out,['audit-'+k+'.csv' for k in ('dev','test','means','effects','rescue','paired')])
if __name__=='__main__':main(Path(sys.argv[1]))
