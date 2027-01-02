import pandas as pd,numpy as np,sys
B=sys.argv[1]; r=np.random.default_rng(1); pd.set_option('display.width',250)
ci=lambda x:(lambda b:f'{100*x.mean():.1f} [{100*np.quantile(b,.025):.1f}, {100*np.quantile(b,.975):.1f}]')(x[r.integers(0,len(x),(10000,len(x)))].mean(1))
d=pd.read_csv(B+'/co.csv'); print('seeds',d.seed.nunique()); print((d.groupby(['law','G','frames','dev','set'],sort=False)[['midS','midE','none','false','four','fourrest','A','B','C','D','unrelated','once']].mean()*100).round(1).to_string())
m=d[(d.G==16)&(d.law=='both')&(d.frames==513)]
for v in m.dev.unique():
    q=m[m.dev==v].pivot(index='seed',columns='set',values='four'); print(v,'Final',ci(q.Final.values),'Final-Join',ci((q.Final-q.Join).values),'Final-no move',ci((q.Final-q['Final no move']).values))
e=pd.read_csv(B+'/ends.csv'); print('front end'); print((e.groupby('mix')[['sep','graph','all','A','B','C','D']].mean()*100).round(1).to_string()); print('all, by seed',ci(e.groupby('seed')['all'].mean().values))
import os,pickle
if os.path.exists(B+'/all.pkl'):
    sys.path.insert(0,'.'); O=pickle.load(open(B+'/all.pkl','rb')); f=lambda z:(lambda z:f'{np.nanmean(z):+.1f} ± {1.96*np.nanstd(z,ddof=1)/np.isfinite(z).sum()**.5:.1f}')(np.asarray(z,float)); print('Final - Join')
    for v in dict.fromkeys(k[0] for k in O):
        a,b=O[v,'Join'],O[v,'Final']; big=lambda o,i:np.mean([o[w][:,i] for w in('same','traits','face')],0)
        print(v,'| exception and change',f(b['예외0']-a['예외0']),'| with 20% discord',f(b['예외.2']-a['예외.2']),'| eight worlds',f(b['여덟']-a['여덟']),'| unheard',f(b['못들']-a['못들']),'| big unlived',f(big(b,0)-big(a,0)),'| big changed',f(big(b,1)-big(a,1)),'| 48 kinds',f(b['종류48']-a['종류48']),'|',' '.join(f'F{k} {f(b[k]-a[k])}' for k in (3,5,6)))
