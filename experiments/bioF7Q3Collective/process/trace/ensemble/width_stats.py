from early_stats import *
def main(out):
    keys=['d','arm','chain','own','r','k']
    for name,n,first in [('width-dev.csv',4,81001),('width-test.csv',256,81101)]:
        z=pd.read_csv(out/name)
        assert z.seed.unique().tolist()==list(range(first,first+n)) and len(z)==n*280
        assert np.isfinite(z.select_dtypes('number')).all().all()
        assert not z.duplicated(keys+['seed']).any()
        print(name,'max formula error',z.err.max(),'eligible source rows',z.tested.sum())
        assert z.err.max()<1e-5 and (z.spill+z.keep<=24).all()
        assert (z.ok<=z.pre).all() and (z.ok<=z.learn).all()
    W=weights(20270127)
    rows=[]
    for key,g in z.groupby(keys):
        g=g.sort_values('seed')
        assert g.seed.nunique()==len(g)==256
        q=dict(zip(keys,key))
        for col in ['pre','top','learn','ok','stable']:q[col]=g[col].mean()/36
        for col in ['peer','spill','keep','center','active']:q[col]=g[col].mean()/24
        q['other']=g.other.mean()/12
        q['ctrl']=g.ctrl.mean()
        q['separated']=g.p.eq(3).sum()
        q['worstMedian']=g.weakest.median()
        q['N']=g.ok.eq(36).sum()
        q['recover']=g.top.eq(36).sum()
        q['lo'],q['hi']=interval(q['N']/256)
        q['rlo'],q['rhi']=interval(q['recover']/256)
        q['dl'],q['dh']=ci(W,(g.peer-g.spill)/24)
        q['behavior']=int(q['N']/256>=.8 and q['lo']>.70 and q['dl']>0)
        q['group']=int(q['recover']/256>=.8 and q['rlo']>.70)
        q['maxError']=g.err.max()
        rows.append(q)
    s=pd.DataFrame(rows);csv(s,out/'width-means.csv')
    e=z.query('chain==1 and k==6').copy()
    e['choice']=e.arm+'-'+e.r.astype(str)
    csv(e.pivot(index=['seed','d'],columns='choice',values='ok').reset_index(),out/'width-primary.csv')
    rows=[]
    for d in [0,1]:
        sd=s.query('arm=="prior" and chain==1 and k==6 and d==@d')
        win=sd.loc[sd.N>=.8*256,'r'].tolist()
        print('d',d,'observed >=80%',win,'exact',win==list(range(6,11)))
        z1=e[e.d==d]
        v=z1.pivot(index='seed',columns='choice',values='ok').eq(36).astype(int)
        lowers=[]
        for x,y in [('prior-8','prior-12'),('prior-8','thin-8'),('prior-8','lag-8'),('bank-8','bank-12'),('bank-8','tied-8')]:
            a=v[x]-v[y]
            lo,hi=ci(W,a)
            if x=='prior-8':lowers.append(lo)
            rows.append([d,x,y,a.mean(),lo,hi,int((a>0).sum()),int((a<0).sum())])
        print('prior 8 pass including controls',bool(sd[sd.r==8].behavior.iloc[0] and min(lowers)>0))
        bank=z1.query('choice=="bank-8"')
        print('bank 8 separated/behavior/recovered',sum(bank.p==3),sum(bank.ok==36),sum(bank.top==36))
        print('tied 8 behavior',v['tied-8'].sum())
    csv(pd.DataFrame(rows,columns='d x y gain low high wins losses'.split()),out/'width-effects.csv')
    digest(out,['width-'+n+'.csv' for n in ('dev','test','means','effects','primary')])
if __name__=='__main__':main(Path(sys.argv[1]))
