import sys;sys.path.insert(0,'/tmp')
import s10; from s10 import *
import time
random.seed(9)
P=dict(W0=.03405,TX=3.333,TA=3.423,TB=6.256,PC=.7865,TH=1.327,VT=6,SC=.5,DM=26,EP=.6,GE=5,GI=.5,ES=.4,ETA=.05,DP=.03,FA=.15,TF=60)
FIX=" GL 0 HR 0 SZ 48 NEWR 1 NOI .02"
def st(p):return ' '.join(f'{k} {v:.4g}' for k,v in p.items())+FIX
s10.B=''
def ev(p,seeds):
    x=st(p);v=[]
    for s in seeds:
        a=go(X(8),x,s);a=a[-1] if a else -1
        if not v and a<72:return None
        c=go(CH,x,s);c=sum(c[3:])/3 if c else -1
        if not v and c<45:return None
        b=go(X(2),x,s);v.append((c,a,b[-1] if b else -1))
    return [sum(t[i] for t in v)/len(v) for i in range(3)]
sc=lambda m:min(m[0]-72,m[1]-83,m[2]-85) if m else -99
SE=range(21,26);top=[]
def mut(p):
    q=dict(p)
    for k in random.sample(list(P),random.choice([2,3,4])):q[k]*=random.choice([.6,.75,.87,1.15,1.33,1.6])
    q['EP']=min(q['EP'],.95);return q
t0=time.time()
top.append((sc(ev(P,SE)),P));print(top[0][0],flush=True)
def w(_):
    if time.time()-t0>float(sys.argv[1]):return
    base=random.choice(sorted(top,key=lambda t:-t[0])[:5])[1];p=mut(base);m=ev(p,SE);s=sc(m)
    if m:top.append((s,p));print(round(s,1),[round(z) for z in m],'|',st(p),flush=True)
with ThreadPoolExecutor(2) as e:list(e.map(w,range(100000)))
print('END')
