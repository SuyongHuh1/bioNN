"""Paired inference. Each row aggregates all role assignments within one seed."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'irregular'))
from future_stats import pd, np, weights, csv, ci, interval, digest, check

keys='d mix env boundary mode noise write read reps'.split()
main="d==0 and mix=='noBB' and noise==0"
def regression(out):
    old=pd.read_csv(out/'reference.csv').query("gap==-1 and kind=='tag' and noise==0")
    curr=pd.read_csv(out/'dev.csv').query(
        "boundary=='reset' and mode=='tag' and noise==0 and write=='native' and read=='native'")
    ix=['seed','d','mix','env']
    fields='pre sep graph switch near far links ok after own peer spill keep'.split()
    x=curr[curr.reps==6].set_index(ix).sort_index()
    y=old.set_index(ix).sort_index()
    assert len(y)==len(x)==144
    pd.testing.assert_frame_equal(x[fields],y[fields])
    assert curr[curr.reps==24].set_index(ix).sort_index().ok.equals(y.final)
    print('matched alignment native tag',len(x),'rows',len(fields)+1,'fields')

def analyze(out):
    z=check(out,'',748,94001)
    assert not z.duplicated(['seed']+keys).any()
    assert z.groupby(keys).size().eq(256).all()
    assert (z.ok<=z.pre*3).all() and (z.graph<=z.sep).all() and (z.spill+z.keep<=24).all()
    x=z[(z.noise==0)&(z.read=='native')&(z.write!='self')]
    same=['seed','d','mix','env','boundary','mode','reps']
    assert x.groupby(same).columns.nunique().eq(1).all()
    assert x.groupby(same).after.nunique().eq(1).all()
    z['joint']=((z.sep==12)&(z.graph==12)&(z['switch']==12)&(z.ok==36)).astype(int)
    z['select']=(z.near-2*z.far)/24
    z['transfer']=(z.peer-z.spill)/24
    for col,den in dict(pre=12,sep=12,graph=12,switch=12,ok=36,after=36,
                        own=36,peer=24,spill=24,keep=24,links=72).items():
        z[col]=z[col]/den
    for col in ['columns','l1','changes']:z[col]/=36*z.reps.clip(lower=1)
    metrics='select transfer ok joint own peer spill keep after changes columns l1'.split()
    means=z.groupby(keys)[['pre','sep','graph','switch','links']+metrics].mean().reset_index()
    means['N']=(means.joint*256).round().astype(int)
    lim=np.array([interval(u) for u in means.joint])
    means['lo'],means['hi']=lim[:,0],lim[:,1]
    means['passed']=((means.N>=205)&(means.lo>.7)).astype(int)
    csv(means[means.noise==0],out/'means.csv')
    csv(means.loc[means.noise==1,['env','mode','links']],out/'null.csv')
    v=z.query(main).sort_values('seed')
    csv(v.query("boundary=='reset' and env=='iid' and mode=='tag' and reps==6")[
        ['seed','write','read']+metrics],out/'paired.csv')
    arm=['env','boundary','mode','write','read','reps']
    data={i:a.set_index('seed')[metrics] for i,a in v.groupby(arm)}
    w=weights(20270208)
    rows=[]
    def contrast(env,boundary,k,label,u):
        assert u.shape==(256,len(metrics)) and not u.isna().any().any()
        lo,hi=np.quantile(w@u.to_numpy(),[.025,.975],axis=0)
        for name,m,l,h in zip(metrics,u.mean(),lo,hi):
            rows.append([env,boundary,k,label,name,m,l,h])
    for k in [6,24]:
        for env in v.env.unique():
            def get(b='reset',m='tag',a='native',r='native'):
                return data[env,b,m,a,r,k]
            for m in ['tag','passive']:
                a=get(m=m)
                for control in ['swap','self']:
                    contrast(env,'reset',k,m+'-write-'+control,a-get(m=m,a=control))
                contrast(env,'reset',k,m+'-read-self',a-get(m=m,r='self'))
                contrast(env,'reset',k,m+'-write-swap-selfread',
                         get(m=m,r='self')-get(m=m,a='swap',r='self'))
            contrast(env,'reset',k,'passive-flat',get(m='passive')-get(m='flat'))
            contrast(env,'reset',k,'passive-tag',get(m='passive')-get())
            if env in ['both','iid']:
                contrasts=[]
                for b in ['linked','independent']:
                    for control in ['perm','flat','event','tag']:
                        u=get(b,'passive')-get(b,control)
                        contrast(env,b,k,'passive-'+control,u)
                        if control=='perm':contrasts.append(u)
                contrast(env,'interaction',k,'passive-perm',contrasts[0]-contrasts[1])
    e=pd.DataFrame(rows,columns='env boundary reps contrast metric diff lo hi'.split())
    csv(e,out/'effects.csv')
    def better(env,b,name,crit):
        a=e.loc[(e.env==env)&(e.reps==6)&(e.boundary==b)&(e.contrast==name)]
        return bool(a.set_index('metric').loc[crit,'lo'].gt(0).all())
    print('primary write',better('iid','reset','tag-write-swap',['ok','transfer']))
    print('passive vs flat',better('iid','reset','passive-flat',['ok','select']))
    print('physical timing',all(better('both',b,'passive-perm',['ok','select'])
          for b in ['linked','interaction']))
    print('native absolute passes by mode')
    summary=means.query("noise==0 and write=='native' and read=='native' and reps==6").groupby('mode').passed.agg(["sum","size"])
    for method,row in summary.iterrows():print(method,row["sum"],row["size"])
    digest(out,['dev.csv','test.csv','means.csv','null.csv','paired.csv','effects.csv'])

if __name__=='__main__':
    out=Path(sys.argv[1])
    if len(sys.argv)>2 and sys.argv[2]=='audit':regression(out)
    else:analyze(out)
