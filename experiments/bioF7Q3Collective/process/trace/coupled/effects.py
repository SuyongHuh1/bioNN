from report import Path,sys,pd,np,weights,interval,ci,digest,csv,derive,check
def main(out):
    z=derive(check(out,'dir-',72,90001))
    W=weights(20270204)
    rows=[];comp=[];diag=[]
    for (env,noise),v in z.groupby(['env','noise']):
        metrics=['anyOpen','allSix'] if noise else ['joint','select','result','peerR','spillR']
        v=v.assign(peerR=v.peer/24,spillR=v.spill/24)
        q=v.pivot(index='seed',columns='kind',values=metrics)
        assert len(q)==256 and not q.isna().any().any()
        for kind,t in v.groupby('kind'):
            r=dict(env=env,noise=noise,kind=kind)
            if not noise:
                r['N']=int(t.joint.sum())
                r['lo'],r['hi']=interval(t.joint.mean())
                r['threshold']=int(r['N']>=205 and r['lo']>.7)
                for m in ['pre','sep','graph','switch','ok','after','final','own','peer','spill','keep','near','far']:
                    n=12 if m in ['pre','sep','graph','switch','far'] else 24 if m in ['peer','spill','keep','near'] else 36
                    r[m]=t[m].mean()/n
                r['select']=t['select'].mean()
            else:
                r['allSix']=t.allSix.mean();r['anyOpen']=t.anyOpen.mean()
            r['passRate']=t.passRate.mean()
            if kind!='adapt':r['addPerVisit']=t.addPerVisit.mean()
            rows.append(r)
            if kind=='dir':continue
            s=dict(env=env,noise=noise,control=kind)
            for m in metrics:
                diff=q[m]['dir']-q[m][kind]
                s[m]=diff.mean()
                s[m+'L'],s[m+'H']=ci(W,diff)
            comp.append(s)
        w=v[v.kind=='pulse']
        counts=w[['n00','n01','n10','n11']].to_numpy()
        passes=w[['p00','p01','p10','p11']].to_numpy()
        assert (passes<=counts).all()
        r=dict(env=env,noise=noise)
        # Exact raw and gated sums, both using the same state trajectory.
        val=np.array([0,-17,-17,30])/16
        assert (counts@val==w.raw).all() and (passes@val==w.filtered).all()
        if env in ('grid','iid'):
            for c in ('00','01','10','11'):
                r['n'+c]=w['n'+c].sum()
                r['g'+c]=w['p'+c].sum()/r['n'+c]
            n=counts.sum(1)
            for name,val in [('before',w.raw),('after',w.filtered),('shift',w.filtered-w.raw)]:
                r[name]=val.sum()/n.sum()
                r[name+'L'],r[name+'H']=np.quantile((W@val)/(W@n),[.025,.975])
            diag.append(r)
    a=pd.DataFrame(rows);e=pd.DataFrame(comp)
    csv(a,out/'dir-means.csv');csv(e,out/'dir-effects.csv')
    csv(pd.DataFrame(diag),out/'dir-bias.csv')
    s=e[e.env=='iid'].set_index(['noise','control'])
    def better(k):
        x=s.loc[(0,k)]
        return x.selectL>0 and x.resultL>0
    print('mitigation',bool(better('pulse') and s.loc[(1,'pulse')].allSixH<0),
          'write benefit',bool(better('bare') and better('stale')))
    print('dir over absolute threshold',a.query("kind=='dir' and threshold==1").env.tolist())
    digest(out,['dir-'+x+'.csv' for x in ['dev','test','means','effects','bias']])
if __name__=='__main__':main(Path(sys.argv[1]))
