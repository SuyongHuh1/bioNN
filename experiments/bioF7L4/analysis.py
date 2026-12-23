import json,numpy as np,pandas as pd
K=json.load(open('arms.json'));C=pd.read_csv('cases.csv');M=C.groupby(['task','rule']).mean(numeric_only=True).drop(columns='seed')
print(M.reindex([(t,r) for t in K['tasks'] for r in K['use'][t]]).round(1)[['stored1','two_step1','group1','recognized','just_after','ctx_stored','ctx_linear','ctx_sense','links','links_all','found','false']].to_string());P=C.set_index(['task','rule','seed']).sort_index()
def z(t,a,b,m):return (P.loc[(t,a)][m]-P.loc[(t,b)][m]).values
def ci(x):s=x.std(ddof=1)/len(x)**.5;return f'{x.mean():+.2f} [{x.mean()-3.5*s:+.2f}, {x.mean()+3.5*s:+.2f}]'
def show(n,L):print(n,' | '.join(f'{t} {a}-{b} {m} '+ci(z(t,a,b,m)) for t,a,b,m in L))
show('1',[(t,'self','told','stored1') for t in ('even','len','flick')]);show('2',[(t,'self','P5R','stored1') for t in ('len','flick','part64')]+[(t,'self','P5R','ctx_stored') for t in ('ctx32','ctx64')])
show('3',[(t,'inner','self','recognized') for t in ('part64','ctx64')]);print('4',ci(z('ctx64mix','inner','self','recognized')-z('ctx64','inner','self','recognized')),'| mix',ci(z('ctx64mix','inner','self','recognized')))
show('5',[(t,'inner-keep','self','recognized') for t in ('part64','ctx64')]);show('6',[(t,'inner-keep','self','ctx_stored') for t in ('ctx32','ctx64')])
show('보조',[('ctx32','inner','self','ctx_stored'),('ctx64','inner','self','ctx_stored'),('ctx64mix','inner','self','ctx_stored'),('ctx64mix','inner-keep','self','ctx_stored'),('part64','inner-keep','self','stored1'),('len','self','told','ctx_stored'),('flick','self','told','ctx_stored'),('ctx32','self','told','ctx_stored'),('ctx32','inner-keep','self','stored1'),('ctx64','inner-keep','self','stored1')])
