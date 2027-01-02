import pandas as pd,numpy as np,glob
rng=np.random.default_rng(20270211)
def ci(x):
    b=x[rng.integers(0,len(x),(10000,len(x)))].mean(1);return [round(100*float(v),2) for v in (x.mean(),*np.quantile(b,[.025,.975]))]
def wil(k,n,z=1.96):
    p=k/n;c=(p+z*z/2/n)/(1+z*z/n);h=z*((p*(1-p)/n+z*z/4/n/n)**.5)/(1+z*z/n);return [round(100*(c-h),1),round(100*(c+h),1)]
T=['once','S3E3','S3E6','S3E24','mix12','mix24','slip','slip12','free64']
d=pd.read_csv('c_main.csv');c=d[d.structure==0]
pd.set_option('display.width',250)
print('seeds',d.seed.nunique());print((c.groupby(['mult','arm'],sort=False)[['sep','both']+T].mean()*100).round(1).to_string())
print('graph exact by structure 0 chain 1 pair 2 none 3 triangle');print((d.pivot_table(index='arm',columns=['structure','mult'],values='graph',sort=False)*100).round(1).to_string())
print('wrong links, none',(d[d.structure==2].pivot_table(index='arm',columns='mult',values='wrong')/3*100).round(2).to_string())
for M in (8,16,32):
    q=c[c.mult==M].pivot(index='seed',columns='arm',values='S3E6');m=c[(c.mult==M)&(c.arm=='contact')]
    k=int((q.contact>.9999).sum());print(M,'contact',ci(q.contact.values),'-old',ci((q.contact-q.old).values),'full12',k,wil(k,256),'mix24 full12',int((m.mix24>.9999).sum()),'once',ci(m.once.values))
for f in sorted(glob.glob('c_*.csv')):
    if 'main' in f:continue
    x=pd.read_csv(f);print(f);print((x[(x.structure==0)&x.arm.isin(['old','scene','contact','given'])].groupby(['mix','env','mult','arm'],sort=False)[['sep','both']+T].mean()*100).round(1).to_string());y=x[x.arm.isin(['old','contact'])];print((y.pivot_table(index=['mix','arm'],columns='structure',values='graph')*100).round(1).to_string())
