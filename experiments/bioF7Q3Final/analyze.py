import pandas as pd,numpy as np,sys
B=sys.argv[1]; r=np.random.default_rng(1); pd.set_option('display.width',250)
ci=lambda x:(lambda b:f'{100*x.mean():.1f} [{100*np.quantile(b,.025):.1f}, {100*np.quantile(b,.975):.1f}]')(x[r.integers(0,len(x),(10000,len(x)))].mean(1))
d=pd.read_csv(B+'/co.csv'); print('seeds',d.seed.nunique()); print((d.groupby(['law','G','frames','dev','set'],sort=False)[['midS','midE','none','false','four','fourrest','A','B','C','D','unrelated','once']].mean()*100).round(1).to_string())
m=d[(d.G==16)&(d.law=='both')&(d.frames==513)]
for v in m.dev.unique():
    q=m[m.dev==v].pivot(index='seed',columns='set',values='four'); print(v,'Final',ci(q.Final.values),'Final-Join',ci((q.Final-q.Join).values),'Final-no move',ci((q.Final-q['Final no move']).values))
e=pd.read_csv(B+'/ends.csv'); print('front end'); print((e.groupby('mix')[['sep','graph','all','A','B','C','D']].mean()*100).round(1).to_string()); print('all, by seed',ci(e.groupby('seed')['all'].mean().values))
