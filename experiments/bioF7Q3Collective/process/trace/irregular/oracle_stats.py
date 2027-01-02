from future_stats import Path,sys,pd,np,weights,interval,ci,digest,csv,check
def main(out):
    z=check(out,'or-',7,86001)
    W=weights(20270201)
    assert not z.duplicated(['seed','arm']).any() and (z.fgraph==12).all()
    rows=[];cells=[]
    for name,g in z.groupby('arm'):
        x=g.sort_values('seed')
        p=(x.op==36).astype(int)
        h=(x.fop==36).astype(int)
        rec=dict(arm=name,graph=sum(x.graph==12),pre=sum(x.pre==12),op=p.sum(),fixedPre=sum(x.fpre==12),fixedOp=h.sum(),weak=x.weak.median(),indirect=x.indirect.median())
        rec['glo'],rec['ghi']=interval(rec['graph']/256)
        rec['lo'],rec['hi']=interval(h.mean())
        rec['gain']=(h-p).mean()
        rec['dl'],rec['dh']=ci(W,h-p)
        if name in ('iid','shuffled'):print(name,'pass',bool(rec['graph']/256<.8 and h.mean()>=.8 and rec['lo']>.70 and rec['dl']>0))
        rows.append(rec)
        for i,ref in enumerate([.5,.25,0,0],1):
            n=x['n'+str(i)].sum()
            if n:
                y=x['s'+str(i)].sum()/n
                cells.append([name,i,n,ref,y,abs(y-ref)])
    s=pd.DataFrame(cells,columns='arm category pairs expected observed error'.split())
    print('qualifying cells',sum(s.pairs>=5000),'max abs error',s.query('pairs>=5000').error.max())
    csv(pd.DataFrame(rows),out/'or-means.csv');csv(s,out/'or-moments.csv')
    csv(z[['seed','arm','graph','op','fop']],out/'or-seeds.csv')
    digest(out,['or-'+n+'.csv' for n in ['dev','test','means','moments','seeds']])
if __name__=='__main__':main(Path(sys.argv[1]))
