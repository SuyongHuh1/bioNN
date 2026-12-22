import numpy as np,os,glob
W=os.environ.get('RAW','raw');pc=np.vectorize(lambda x:bin(int(x)).count('1')*25)
n='seed type rev inh b0 ca cb ci sa sb sab tot hurt pused fa mb w fl ta tb tab'.split()
def load(i,ok=lambda s:True):
    L=[l.strip().split(',') for f in sorted(glob.glob(f'{W}/*-{i}.csv')) for l in open(f)];L=[l for l in L if ok(int(l[1]))]
    Q=np.array([l[1:] for l in L if l[0]=='R'],float);return sum(l[0]=='A' for l in L),sum(l[0]=='A' and l[5]=='15' for l in L),{k:Q[:,j] for j,k in enumerate(n)}
def avg(x):
    u,i,c=np.unique(x,return_inverse=True,return_counts=True);s=np.cumsum(c);return (s-(c-1)/2)[i]
def part(x,y,Z):
    X=np.column_stack([np.ones(len(x))]+[avg(z) for z in Z]);f=lambda v:avg(v)-X@np.linalg.lstsq(X,avg(v),rcond=None)[0];return np.corrcoef(f(x),f(y))[0,1]
a,p,D=load(2);S=np.unique(D['seed']);idx={s:np.where(D['seed']==s)[0] for s in S};g=np.random.default_rng(0)
x=D['sab']/(D['sa']+D['sb']-D['sab']);y=D['hurt']/np.maximum(D['tot'],1);b=[]
for _ in range(2000):
    k=np.concatenate([idx[s] for s in g.choice(S,len(S))]);b.append(part(x[k],y[k],[D['sa'][k],D['sb'][k]]))
print('A 만점',p,'/',a,'조건',len(x),'주지표 부분순위상관 %.3f'%part(x,y,[D['sa'],D['sb']]),np.percentile(b,[2.5,97.5]).round(3),'세포겹침 평균 %.3f'%(D['ci']/(D['ca']+D['cb']-D['ci'])).mean())
for i in (2,4,6,8):
    a,p,D=load(i,lambda s:s<91032);fa=pc(D['fa']);mb=pc(D['mb']);print('억제',i,'/16 A 만점',p,'/',a,'세포겹침 %.3f 최종A %.1f B %.1f 한선 손상%% %.1f'%((D['ci']/np.maximum(D['ca']+D['cb']-D['ci'],1)).mean(),fa.mean(),mb.mean(),100*D['hurt'].sum()/D['tot'].sum()))
