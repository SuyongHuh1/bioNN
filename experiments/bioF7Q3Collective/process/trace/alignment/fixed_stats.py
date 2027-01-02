"""Complete evidence-plan.md without tuning the table or choosing cutoffs."""
from pathlib import Path
import sys
from report_align import check, weights, ci, interval, digest, np, pd, csv

def contrast(row, field, values, W):
    row[field] = values.mean()
    row[field+'L'], row[field+'H'] = ci(W, values)

def main(out):
    W = weights(20270207)
    a = check(out,'disc-',8,93001)
    b = check(out,'fix-',72,93001)
    assert len(pd.read_csv(out/'table.csv')) == 112
    assert not a.duplicated(['seed','env']).any()
    assert not b.duplicated(['seed','env','kind','noise']).any()
    assert ((a.n1+a.n0 == a.k)&(a.n1<=a.h1)&(a.t1<=a.n1)&(a.t0<=a.n0)).all()
    assert (b.graph<=b.sep).all() and (b.ok<=b.pre*3).all() and (b.spill+b.keep<=24).all()
    assert b.groupby(['env','noise','seed']).sep.nunique().eq(1).all()
    summaries, comparisons, identification = [], [], []
    for env, x in a.groupby('env'):
        x = x.sort_values('seed')
        assert len(x)==256
        valid = x[(x.pos>0)&(x.neg>0)]
        item = dict(env=env, eligible=len(valid))
        for key in ['phase','time','blind','post']:
            item[key+'A'] = valid[key+'A'].mean()
            item[key+'B'] = x[key+'B'].mean()
        for key in ['h1','k','n1','t1','n0','t0']:
            item[key] = x[key].sum()
        if len(valid)==256:
            contrast(item,'extra',valid.blindA-valid.timeA,W)
        elif len(valid):
            diff=(valid.blindA-valid.timeA).to_numpy()
            item['extra']=diff.mean()
            draws=np.random.default_rng(20270207).choice(diff,(10000,len(diff)))
            item['extraL'],item['extraH']=np.quantile(draws.mean(1),[.025,.975])
        identification.append(item)
    b['joint']=((b.sep==12)&(b.graph==12)&(b['switch']==12)&(b.ok==36)).astype(int)
    b['select']=(b.near-2*b.far)/24
    for col,den in dict(ok=36,final=36,spill=24,keep=24,own=36,peer=24,links=72,
                        pre=12,graph=12,sep=12,writes=1539*12).items():
        b[col]=b[col]/den
    for (env,noise),x in b.groupby(['env','noise']):
        for kind,v in x.groupby('kind'):
            assert len(v)==256
            row=dict(env=env,noise=noise,kind=kind)
            if noise==0:
                row['N']=v.joint.sum()
                row['L'],row['H']=interval(v.joint.mean())
                row['passed']=int(row['N']>=205 and row['L']>.7)
                for c in ['pre','sep','graph','select','ok','final','own','peer','spill','keep']:
                    row[c]=v[c].mean()
            row['links']=v.links.mean()
            row['writes']=v.writes.mean()
            summaries.append(row)
        for k,control in [('evidence','phase'),('small','evidence'),('blind','phase'),
                          ('post','blind'),('phase','tag'),('evidence','tag')]:
            row=dict(env=env,noise=noise,model=k,control=control)
            for col in (['links'] if noise else ['select','ok','joint','spill','final']):
                z=x.pivot(index='seed',columns='kind',values=col).sort_index()
                assert z.shape==(256,6) and not z.isna().any().any()
                contrast(row,col,z[k]-z[control],W)
            comparisons.append(row)
    t, s, e=map(pd.DataFrame,[identification,summaries,comparisons])
    for data,name in [(t,'fix-time'),(s,'fix-means'),(e,'fix-effects')]:
        csv(data,out/(name+'.csv'))
    p=e.query("env=='both' and model=='evidence' and control=='phase'").set_index('noise')
    q=e.query("env=='both' and model=='small' and noise==0").iloc[0]
    print('additional time information',bool(t.set_index('env').loc['both','extraL']>0))
    print('clean benefit',bool(p.loc[0,'selectL']>0 and p.loc[0,'okL']>0 and p.loc[1,'linksH']<=0))
    print('within 2pp in both',all(q[c+'L']>=-.02 and q[c+'H']<=.02 for c in ['select','ok']))
    print('absolute passes',int(s.passed.sum()))
    digest(out,[i+'.csv' for i in 'table disc-dev disc-test fix-dev fix-test fix-time fix-means fix-effects'.split()])

if __name__=='__main__':
    main(Path(sys.argv[1]))
