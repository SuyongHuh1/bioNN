"""실제 표 넷을 단서 x 상황 x 답(-1은 빈칸)으로. 나라 자료는 때가 둘이다."""
import numpy as np,pandas as pd; from pathlib import Path; H=Path(__file__).resolve().parent; D=H/'data'; V=4
def code(X):      # 가장 흔한 셋은 그대로, 나머지는 하나로
    Y=np.full(X.shape,-1)
    for j in range(X.shape[1]): x=X[:,j]; ok=x>=0; v,n=np.unique(x[ok],return_counts=True); m={k:min(i,V-1) for i,k in enumerate(v[np.argsort(-n)])}; Y[ok,j]=[m[k] for k in x[ok]]
    return Y
def lang(f,low):
    d=pd.read_csv(D/f,usecols=['Language_ID','Parameter_ID','Value'],dtype=str); d=d[d.Value.str.fullmatch(r'\d+',na=False)]; d=d.drop_duplicates(['Language_ID','Parameter_ID']); T=d.pivot(index='Language_ID',columns='Parameter_ID',values='Value').apply(pd.to_numeric); T=T[T.notna().sum(1)>=low]; T=T.loc[:,T.notna().mean()>=.6]; return code(T.fillna(-1).to_numpy(int))
def votes():
    r=pd.read_csv(D/'rollcalls.csv',usecols=['rcid','date']); r=r[r.date>='1990'].rcid; d=pd.read_csv(D/'unvotes.csv'); d=d[d.rcid.isin(r)].drop_duplicates(['country','rcid']); d['v']=d.vote.map({'yes':0,'no':1,'abstain':2}); T=d.pivot(index='country',columns='rcid',values='v'); T=T[T.notna().mean(1)>=.6]; T=T.loc[:,T.notna().mean()>=.8]; return code(T.fillna(-1).to_numpy(int))
def nations(y1=1995,y2=2019):
    a,b=pd.read_csv(D/'energy.csv'),pd.read_csv(D/'co2.csv'); a=a[a.iso_code.notna()].set_index(['iso_code','year']); b=b[b.iso_code.notna()].set_index(['iso_code','year']); d=a.join(b,how='outer',rsuffix='_b'); d=d[[c for c in d if pd.api.types.is_numeric_dtype(d[c]) and not any(k in c for k in ('change','cumulative','share_global','_b','temperature'))]]; p,q=(d.xs(y,level='year') for y in (y1,y2)); i=p.index.intersection(q.index); p,q=p.loc[i],q.loc[i]; c=[k for k in d if p[k].notna().mean()>=.7 and q[k].notna().mean()>=.7]; X=[]
    for k in c: t=np.unique(np.nanquantile(p[k],[.25,.5,.75])); X.append([np.where(z[k].notna(),np.searchsorted(t,z[k].fillna(0),side='right'),-1) for z in (p,q)])
    return np.array(X)[:,0].T,np.array(X)[:,1].T,c
def keep(X,top=.7): return np.array([(lambda x:np.bincount(x[x>=0]).max()/max(1,(x>=0).sum())<top)(X[:,j]) for j in range(X.shape[1])])      # 한 답이 7할을 넘는 상황은 뺀다
def load():
    f=D/'tables.npz'
    if not f.exists(): a,b,c=nations(); np.savez(f,wals=lang('wals_values.csv',60),grambank=lang('grambank_values.csv',150),votes=votes(),n1=a,n2=b)
    z=np.load(f); o={k:z[k][:,keep(z[k])] for k in ('wals','grambank','votes')}; k=keep(z['n1'])&keep(z['n2']); o['nations']=(z['n1'][:,k],z['n2'][:,k]); return o
NAME={'wals':'언어 구조 (WALS)','grambank':'문법 은행 (Grambank)','votes':'유엔 표결','nations':'나라별 에너지와 배출'}
def world(T,n,s,A=240,G=40,heard=.25):
    """절반을 겪고 나머지를 묻는다. 나라 자료는 이어서 둘째 때가 오고, 칸의 4분의 1만 새 값을 겪는다. 인공 잡음은 없다."""
    r=np.random.default_rng([s,len(n)]); X1,X2=T[n] if n=='nations' else (T[n],None); a=r.permutation(len(X1))[:A]; g=r.permutation(X1.shape[1])[:G]; X=X1[np.ix_(a,g)]; A,G=X.shape; L=(r.random((A,G))<.5)&(X>=0); mixed=lambda e:[e[i] for i in r.permutation(len(e))]; e1=mixed([(i,j,int(X[i,j])) for i,j in np.argwhere(L) for _ in range(r.choice((1,2,3)))]); W=dict(A=A,G=G,s=s,L=L,X=X,e1=e1,e2=[],Z=X,cat=np.where(X<0,-1,np.where(L,0,1)))
    if X2 is not None: Z=X2[np.ix_(a,g)]; Hd=(r.random((A,G))<heard)&(Z>=0); W.update(Z=Z,H=Hd,e2=mixed([(i,j,int(Z[i,j])) for i,j in np.argwhere(Hd) for _ in range(2)]),cat=np.where((Z<0)|Hd,-1,np.where(L,0,1)))
    return W
if __name__=='__main__':
    T=load()
    for n in T: X=T[n][0] if n=='nations' else T[n]; print(NAME[n],X.shape,f'빈칸 {100*(X<0).mean():.0f}%','가장 흔한 답 %.0f%%'%(100*np.mean([np.bincount(x[x>=0]).max()/(x>=0).sum() for x in X.T])),'답의 수 %.1f'%np.mean([len(np.unique(x[x>=0])) for x in X.T]),*(['둘째 때에 바뀐 칸 %.0f%%'%(100*(T[n][0]!=T[n][1])[(T[n][0]>=0)&(T[n][1]>=0)].mean())] if n=='nations' else []))
