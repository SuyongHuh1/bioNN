import json,numpy as np,pandas as pd
K=json.load(open('arms.json'));C=pd.read_csv('cases.csv');M=C.groupby(['task','rule']).mean(numeric_only=True).drop(columns='seed')
M=M.reindex([(t,r) for t in K['tasks'] for r in K['use'][t]]).round(1)
print(M[['stored1','two_step1','recognized','just_after','ctx_stored','ctx_marked','ctx_rest','cue_marked','cue_rest','links','links_all']].to_string());print(M[M.replays>0][['replays','replay_ok1','replay_ok2','passed','passed_ok']].to_string())
P=C.set_index(['task','rule','seed']).sort_index();T2=('part64','ctx64')
def z(t,a,b,m):return (P.loc[(t,a)][m]-P.loc[(t,b)][m]).values
def ci(x):s=x.std(ddof=1)/len(x)**.5;return f'{x.mean():+.2f} [{x.mean()-3.5*s:+.2f}, {x.mean()+3.5*s:+.2f}]'
def show(n,L):print(n,' | '.join(f'{t} {a}-{b} {m} '+ci(z(t,a,b,m)) for t,a,b,m in L))
L=lambda a,b,m,T=T2:[(t,a,b,m) for t in T]
show('1',L('inner-right','inner','recognized'));show('2',L('inner-right','self','recognized'));show('3',L('inner-right','self','ctx_stored',('ctx32',)+T2));show('4',L('inner-right','inner-keep','ctx_stored',('ctx32',)+T2))
print('5',' | '.join(t+' '+ci(z(t,'want','rest','ctx_marked')-z(t,'want','rest','ctx_rest')) for t in T2))
show('6',L('want','rest','ctx_marked'));show('7',L('want-told','rest','ctx_marked')+L('real','rest','ctx_marked'));show('8',L('want-clear','want','ctx_stored'))
show('보조',L('rest','inner-right','ctx_stored')+L('want','inner-right','ctx_marked')+L('want','any','ctx_marked')+L('want','rest','ctx_rest')+L('want-clear','rest','ctx_marked')+L('want-clear','rest','ctx_rest')+L('want-told','rest','ctx_rest')+L('real','rest','ctx_rest')+L('any','rest','ctx_stored')+L('real','want-told','ctx_marked')+L('inner-right','inner','ctx_stored',('ctx32',))+L('inner-right','self','stored1',('ctx32',)+T2)+L('inner-right','self','links'))
