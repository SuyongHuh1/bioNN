import json,numpy as np,pandas as pd
K=json.load(open('arms.json'));C=pd.read_csv('cases.csv');M=C.groupby(['task','rule']).mean(numeric_only=True).drop(columns='seed')
M=M.reindex([(t,r) for t in K['tasks'] for r in K['use'][t]]).round(1)
print(M[['stored1','recognized','just_after','ctx_stored','ctx_marked','ctx_rest','marked_few','marked_much','cue_marked','cue_rest','links','turns','apart','replay_ok1','replay_ok2']].to_string())
P=C.set_index(['task','rule','seed']).sort_index();T2=('part64','ctx64')
def z(t,a,b,m):return (P.loc[(t,a)][m]-P.loc[(t,b)][m]).dropna().values
def ci(x):s=x.std(ddof=1)/len(x)**.5;return f'{x.mean():+.2f} [{x.mean()-3.5*s:+.2f}, {x.mean()+3.5*s:+.2f}]'
def show(n,L):print(n,' | '.join(f'{t} {a}-{b} {m} '+ci(z(t,a,b,m)) for t,a,b,m in L))
L=lambda a,b,m:[(t,a,b,m) for t in T2]
show('1',L('soon','rest','ctx_marked'));show('2',L('soon','even','ctx_marked')+L('soon','spread','ctx_marked'));show('3',L('soon','many','ctx_stored'));show('4',L('soon','rest','ctx_rest'));show('5',L('soon','rest','ctx_stored'));show('6',L('soon-real','soon','ctx_marked'));show('7',L('rest-more','rest','ctx_stored'))
show('보조',L('soon','many','ctx_marked')+L('soon','many','ctx_rest')+L('soon-told','soon','ctx_marked')+L('soon-told','rest','ctx_marked')+L('soon-real','rest','ctx_marked')+L('soon-real','rest','ctx_rest')+L('soon-real','rest','ctx_stored')+L('even','rest','ctx_marked')+L('spread','rest','ctx_marked')+L('soon','rest','marked_few')+L('soon','rest','marked_much')+L('soon-real','rest','marked_few')+L('soon-real','rest','marked_much')+L('soon','rest','cue_marked')+L('soon','rest','recognized')+L('soon','rest','links')+L('soon','rest-more','ctx_marked'))
