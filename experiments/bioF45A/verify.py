from analysis import *
q=load('../bioF413A/seq').query('seed>=13000 and step==63').copy()
q['acc']=q[['v0','v1','v2','v3']].mean(axis=1)/64
z=df.query('seed<15000 and fixed==0 and xor_task==1 and d==0')
cols=['seed','gap','rev']
for m in ['acc','win']:
 err=(q.set_index(cols)[m]*100-z.set_index(cols)[m]).abs()
 assert len(err)==2048 and err.max()==0
 print(m,len(err),err.max())
