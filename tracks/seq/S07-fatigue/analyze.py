import os
import numpy as np
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib_agg.py')).read().split("if __name__")[0])
W=os.environ.get('RAW','raw')
names=['none','.5/4','1/4','.5/16','1/16','refr1']
pp=run(['0','5'],arms='012345',path=W)
for a in '12345': print('==',names[int(a)]);cmp(pp,a,'0')
for i in range(6):
    L=[l.strip().split(',') for q in SS for l in open(f'{W}/{q}-{i}.csv')];x=np.array([[float(v) for v in l[4:]] for l in L if l[0]=='F']);R_=np.array([[float(l[-2]),float(l[-1])] for l in L if l[0]=='R'])
    for k,n in ((0,'pre'),(2,'post')): print(names[i],n,'dead',(100*(x[:,k]==0).mean()).round(1),'sat',(100*(x[:,k]>.8).mean()).round(1),'mid',(100*((x[:,k]>0)&(x[:,k]<=.8)).mean()).round(1),'part',x[:,k].mean().round(3),'rate',x[:,k+1].mean().round(3))
    print('   overlap cell,event',R_.mean(0).round(3))
