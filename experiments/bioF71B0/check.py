import numpy as np, pandas as pd, csv, sys, math
from fractions import Fraction
from scipy.optimize import linprog
from collections import defaultdict

def proof(x,y):
    Z=np.column_stack((x,np.ones(8,int)))*(2*y[:,None]-1)
    res=linprog(np.zeros(9),A_ub=-Z,b_ub=-np.ones(8),bounds=(None,None))
    if res.success:
        w=np.rint(res.x*100000).astype(object)
        w=list(map(int,w))
        assert min(Z.astype(object)@np.array(w,object))>0
        return ['linear',*w]
    res=linprog(np.zeros(8),A_eq=np.vstack([Z.T,np.ones(8)]),b_eq=np.r_[np.zeros(9),1])
    assert res.success
    q=[Fraction(float(v)).limit_denominator(10**8) for v in res.x]
    d=math.lcm(*(v.denominator for v in q))
    u=[int(v*d) for v in q]
    assert min(u)>=0 and sum(u)>0 and not any(Z.T.astype(object)@np.array(u,object))
    return ['intersection',*u,0]

def bits(m):return (m>>np.arange(8))&1
def mask(v):return int(np.dot(v,1<<np.arange(8)))
mode=sys.argv[1]
dev=mode=='dev'
old=pd.read_csv('../bioF71A/stages.csv').set_index(['seed','type','rev','phase'])
results=[];certs=[]
for s in (range(24000,24002) if dev else range(25000,25032)):
    data=defaultdict(list)
    for line in open(f'../bioF71A/{mode}/{s}.frames'):
        t,r,k,i,m,b,*_=line.split()
        data[s,int(t),int(r),k].append((int(m),[2*((int(b)>>(8*j))&255).bit_count()-8 for j in range(8)]))
    groups=defaultdict(dict)
    for a,t,r,k,n,*v in csv.reader(open(f'{mode}/{s}.csv')):
        groups[int(a),int(t),int(r),k][n]=list(map(int,v))
    assert len(groups)==12 and groups.keys()==data.keys()
    for key,d in groups.items():
        _,t,r,k=key
        scores,x=map(np.array,zip(*data[key]))
        sign=np.array(d['B0'][3:11])
        assert len(d)==11 and (abs(sign)==1).all() and np.array_equal(x@sign,scores)
        for n,(g,p,num,*w) in d.items():
            assert g==(9 if r else 6)+16*(9 if s%2 else 6)
            y=bits(g)
            def gate(w,kind):
                a=np.array(w[:8])
                assert (abs(a)<=2).all()
                if kind in ('T','B0'):assert (a==sign).all()
                if kind.startswith(('B1','B2')):assert min(a*sign)>=int(kind.startswith('B1'))
                if kind=='B0' or kind.endswith('z'):assert w[8]==0
                return mask(x@a>w[8])
            if n.startswith('B4'):
                u,v,h,j=w[:4]
                kind='B2' if n=='B4s' else 'B3'
                assert gate(w[9:],kind)==u and gate(w[18:],kind)==v and max(abs(h),abs(j))<=1
                assert p==mask(h*bits(u)+j*bits(v)>w[8])
            elif n=='B5':
                cls=np.unique(x,axis=0,return_inverse=True)[1].flatten()
                assert num==2**(max(cls)+1)
                for z in set(cls):
                    a=y[cls==z];b=bits(p)[cls==z]
                    assert len(set(b))==1 and sum(a==b)==max(sum(a),len(a)-sum(a))
                if p==g:certs.append([*key,*proof(x,y)])
            else:assert p==gate(w,n)
            a,b=(y==bits(p)).reshape(2,4).sum(axis=1)
            J=(a+b)*12.5
            if n=='T':assert J==max(100*np.mean((scores>th)==y) for th in range(-66,65,2))
            if not dev and n in ('B0','B5'):assert J==old.loc[key,'J' if n=='B0' else 'counts']
            results.append([*key,n,g,p,num,a,b,J,int(J==100)])
cols=['seed','type','rev','phase']
df=pd.DataFrame(results,columns=cols+['name','goal','pred','masks','A','B','J','perfect'])
c=pd.DataFrame(certs,columns=cols+['proof']+list('abcdefghi'))
df.to_csv(mode+'/results.csv',index=False,mode='x')
c.to_csv(mode+'/proof.csv',index=False,mode='x')
summary=df.groupby(['phase','name']).agg({'A':'mean','B':'mean','J':'mean','perfect':'sum','masks':'mean'})
summary.to_csv(mode+'/summary.csv',mode='x')
print(summary)
print(c.groupby(['phase','proof']).size())
