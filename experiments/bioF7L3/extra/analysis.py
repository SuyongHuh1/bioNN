import numpy as np,pandas as pd
C=pd.read_csv('cases.csv');print(C.groupby(['task','rule']).mean(numeric_only=True)[['ctx_stored','ctx_linear','ctx_group','ctx_sense','ctx_other','stored1','recognized','just_after','links','links_all']].round(1).to_string());P=C.set_index(['task','rule','seed'])
def d(t,a,b,m):
    z=(P.loc[(t,a)][m]-P.loc[(t,b)][m]).values;s=z.std(ddof=1)/len(z)**.5;return f'{t} {a}-{b} {m} {z.mean():+.2f} [{z.mean()-3.5*s:+.2f}, {z.mean()+3.5*s:+.2f}]'
for t in ('rand-ctx','part-ctx'):
    for a,b in (('inner','both'),('inner','inner-shuffled'),('inner-shuffled','both'),('inner-raise','both'),('inner-lower','both')):print(d(t,a,b,'ctx_stored'),'|',d(t,a,b,'ctx_linear'),'|',d(t,a,b,'stored1'))
