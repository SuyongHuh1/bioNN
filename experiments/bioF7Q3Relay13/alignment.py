from analyze import *
# Per observed spike, direct signed weight reaching the readout interval.
# No AGE gain, feedback, firing threshold or additional activity.
for block in [489,490]:
    result=[]
    for i in range(block*1000,block*1000+16):
        raw=list(csv.reader(Path(f'{i}.txt').read_text().splitlines()))
        with open(f'{i}.bin','rb') as f:
            W=np.fromfile(f,'f4',2*192*96).reshape(2,192,96).astype(float)
            d=np.fromfile(f,'u1',192*96).reshape(192,96).astype(int)
            X=np.fromfile(f,'u1').reshape(128,2,5,192).astype(float)
        t=d[None]+np.arange(21,26)[:,None,None]
        sign=np.repeat([1.,-1.],48)/48
        R=(W[:,None]*((t>=26)&(t<=35))[None])@sign
        for group in ('diff','same','H'):
            vals=[]
            for k,row in enumerate(raw[::2]):
                if row[0]!=group:continue
                b=(int(row[3])-8)*48
                v=X[k,:,:,b:b+48]
                n=v.sum((1,2))
                if n.min()==0:continue
                r=R[:,:,b:b+48]*(1 if int(row[4])==18 else -1)
                z=v/n[:,None,None]
                measured=(z*r).sum((1,2))
                ident=(z*r.mean(2,keepdims=True)).sum((1,2))
                timing=(z*r.mean(1,keepdims=True)).sum((1,2))
                # Factor total (unscaled) change into count and per-spike selectivity.
                w=np.sum(z.mean(0)*(r[1]-r[0]))
                a=np.sum(r.mean(0)*(z[1]-z[0]))
                cnt=np.diff(n).item()*measured.mean()
                assert np.isclose(np.diff(n*measured).item(),cnt+n.mean()*(w+a))
                vals.append([*n,*measured,*(measured-ident),*(measured-timing),cnt,w*n.mean(),a*n.mean(),w,a])
            if vals:
                result.append(dict(seed=i,group=group,trials=len(vals),**dict(zip('n5 n40 m5 m40 id5 id40 time5 time40 countTerm weightTerm activeTerm wPerSpike aPerSpike'.split(),np.mean(vals,0)))))
    save(f'align{block}.csv',result)
    for g in ['diff','same','H']:
        def v(k):return np.array([x[k] for x in result if x['group']==g])
        print(block,g,'matched',v('trials').sum(),'mean n',v('n5').mean(),v('n40').mean())
        for k in ['m','id','time']:
            print(k,'x1000',stats(v(k+'5')*1000),stats(v(k+'40')*1000),'delta',stats((v(k+'40')-v(k+'5'))*1000))
        print('total change x1000',*(k+' '+stats(v(k)*1000) for k in ['countTerm','weightTerm','activeTerm']))
