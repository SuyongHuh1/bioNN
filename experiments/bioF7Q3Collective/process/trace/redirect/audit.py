"""Check branch reuse and matched no-revisit intervention, without filtering primary results."""
from hashlib import sha256
from pathlib import Path
import sys
from analyze import KEY,weights,RNG,load,csv,np,pd
d=Path(sys.argv[1])
idx=['seed']+KEY
def read(tag,first,n):
    x=load(d/(tag+'.csv'),first,n).set_index(idx).sort_index()
    v=pd.read_csv(d/(tag+'-check.csv')).set_index(idx).sort_index()
    assert x.index.equals(v.index)
    assert np.isfinite(v.to_numpy()).all()
    assert (v.valid==np.rint(12*x.stable)).all()
    assert (v.eligible==np.rint(48*x.reach)).all()
    assert (v.good<=v.held).all() and (v.held<=v.valid).all()
    assert (v.good<=np.rint(12*x.ok)).all()
    assert (v.safe<=v.eligible).all() and (v.safe<=4*v.valid).all()
    assert (x.privateMax==0).all()
    assert v.noAlias.between(0,24).all() and v.kept.between(0,48).all()
    assert v.xs('native',level='arm').flipP.eq(0).all()
    w=x.join(v)
    for label,ctrl in [('move','native'),('half','native'),('reverse','native'),('recent','native'),
                       ('once','native'),('givenM','givenN')]:
        l=w.xs(label,level='arm')
        r=w.xs(ctrl,level='arm')
        fields='sep0 graph sep reach distinct stable noAlias eligible safe'.split()
        if label=='once':fields+=['pre','pastRate']
        if label=='givenM':assert l.stable.eq(1).all() and l.graph.eq(1).all()
        assert l[fields].equals(r[fields])
    return w.reset_index()
read('dev',97001,4)
w=read('test',97101,256)
v=w.groupby(KEY)['valid good held cleanM cleanI cleanC cleanX noAlias eligible safe flipP kept dropB dropD'.split()].sum()
for field in 'good held cleanM cleanI cleanC cleanX'.split():
    v[field]=v[field]/v.valid.replace(0,np.nan)
for field,k in [('flipP',48),('kept',48),('noAlias',24),('dropB',12),('dropD',12)]:
    v[field]=v[field]/(256*k)
csv(v.reset_index(),d/'stable.csv')
print('max absolute first-E transfer error', w.localErr.max(), 'private change',w.privateMax.max())
print('max P absolute margin',w.peak.max())
# Paired ratio of sums, including seeds with no surviving matched quartet.
main=w.query("mix=='noBB' and d==0 and env=='both'")
W=weights(RNG)
rows=[]
for k in (1,6,24):
    for arm,ctrl in [('once','native'),('move','native'),('move','reverse'),('move','recent')]:
        def sel(z):return main[(main.arm==z)&(main.k==k)].set_index('seed').sort_index()
        x,y=sel(arm),sel(ctrl)
        assert x.index.equals(y.index)
        fields='good held cleanM cleanI cleanC cleanX'.split()
        diff=(x[fields]-y[fields]).to_numpy()
        n=x.valid.to_numpy()
        assert (W@n>0).all()
        lower,upper=np.quantile((W@diff)/(W@n)[:,None],[.025,.975],axis=0)
        row=dict(k=k,arm=arm,control=ctrl,n=int(n.sum()),seeds=int((n>0).sum()))
        for f,avg,lo,hi in zip(fields,diff.sum(axis=0)/n.sum(),lower,upper):
            row.update({f:avg,f+'L':lo,f+'H':hi})
        rows.append(row)
csv(pd.DataFrame(rows),d/'stable-effects.csv')
print('zero-denominator strata',int(v.valid.eq(0).sum()))
for name in ['dev-check.csv','test-check.csv','ref.csv','stable.csv','stable-effects.csv']:
    print(sha256((d/name).read_bytes()).hexdigest(),name)
