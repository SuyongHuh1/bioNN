from collections import defaultdict
import statistics as st
m=st.mean
ref={};ans=defaultdict(str);er={};bad=set()
for r in open('raw.txt'):
    x=r.split()
    if len(x)==3:i,t,k=x
    elif k=='R19' and x[0]=='100':ref[i,x[1]]=x[2]
for r in open('supp.txt'):
    x=r.split()
    if len(x)==3:
        i,k,v=x
        if v=='burst':bad.add(k)
        else:er[i,k]=float(v)
    elif x==['burst']:bad.add(k)
    else:
        if k=='R19':assert x[2]==ref[i,x[1]]
        if int(x[1])>30:ans[i,k]+=x[2]
ids=sorted({i for i,r in ref})
assert len(ids)==16 and len(ref)==640 and 'R19' not in bad
print('R19 match',len(ref)*16,'bursts',sorted(bad))
def metrics(i,k):
    z=ans[i,k];assert len(z)==160
    h,w,s,t=[100*z.count(c)/160 for c in '10st']
    return er[i,k],h,w,s,t,h-w
print('arm multiplier hit wrong silent tie S')
for k in ['R19','RC','RH']:
    if k in bad:continue
    print(k,*['%.5f'%m(x) for x in zip(*(metrics(i,k) for i in ids))])
    if k!='R19':
        z=[metrics(i,'R19')[-1]-metrics(i,k)[-1] for i in ids]
        e=4.5*st.stdev(z)/4
        print('R19-'+k,'%.4f [%.4f, %.4f]'%(m(z),m(z)-e,m(z)+e))
