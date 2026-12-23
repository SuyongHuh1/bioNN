import json,numpy as np,pandas as pd
K=json.load(open('arms.json'));C=pd.read_csv('cases.csv');ix=pd.MultiIndex.from_product([K['tasks'],K['rules']])
print(C.groupby(['task','rule']).mean(numeric_only=True).drop(columns='seed').reindex(ix).round(1).T.to_string())
def ci(z):
    z=np.asarray(z,float);z=z[~np.isnan(z)];s=z.std(ddof=1)/len(z)**.5;return f'{z.mean():+.2f} [{z.mean()-3.5*s:+.2f}, {z.mean()+3.5*s:+.2f}] 시드{len(z)}'
P=C.set_index(['task','rule','seed'])
def d(t,a,b,m):return f'{t} {a}-{b} {m} '+ci(P.loc[(t,a)][m]-P.loc[(t,b)][m])
print('1',d('part','both','P5R','stored1'));print('2',d('rand','both','P5R','stored1'));print('3',d('part','both','P5R','links'),'|',d('rand','both','P5R','links'))
print('4',d('part','both','trace','stored1'),'|',d('part','both','change','stored1'))
print('5a P5R의 읽기 한계',*[t+' '+ci(P.loc[(t,'P5R')]['ctx_linear']) for t in ('rand-ctx','part-ctx')]);print('5b',*[d(t,'both','P5R','ctx_stored')+' |' for t in ('rand-ctx','part-ctx')])
print('6',d('part','both-link','both','stored1'),'|',d('part-ctx','both-link','both','ctx_stored'));print('7',*[d(t,'both-inner','both','ctx_stored')+' |' for t in ('rand-ctx','part-ctx')])
print('8',ci(P.loc[('part','P5R')]['err_onestep_like_now']))
print('보조');[print(d(t,a,b,m)) for t,a,b,m in [('part','both','P5R','recognized'),('part','both','P5R','just_after'),('part','both','P5R','two_step1'),('part','both','P5R','ctx_sense'),('rand','both','P5R','two_step1'),('part','both-inner','both','stored1'),('rand-ctx','both-inner','both','stored1'),('part','both','P5R','novel'),('part','both','P5R','links_all'),('part','both','P5R','cue_linear')]]
