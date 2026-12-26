from collections import defaultdict
from statistics import mean as m,stdev
import csv,math
ref={r['seed']:r['answers'] for r in csv.DictReader(open('../bioF7Q3Relay4/repeat.csv')) if r['arm']=='F11'}
a={};l={};t=defaultdict(list);err=0
for row in open('raw.txt'):
    typ,i,*v=row.split()
    if typ=='A':
        n,f,y,u,w=map(float,v);a[i]=[100*f/n/96,100*y/f,u,w,w-u,w-u-.02848*(f/96-n*.004726)]
    elif typ=='T':
        z=v[0];assert z[0]==z[7]
        t[i].append((z,*map(float,v[1:-1])))
        err=max(err,float(v[-1]))
    else:
        fixed,k,z,o,b,ad=v
        assert len(z)==160
        l[i,int(fixed),int(k)]=(z,float(o)/160,float(b)/160,float(ad))
assert len(a)==48 and len(l)==384 and err<1e-5
for i in ref:assert ''.join(r[0][0] for r in t[i])==ref[i]
print('baseline & replay 3840/3840, max err',err)
def fmt(v):return ' '.join('%.5f'%m(w) for w in zip(*v))
print('train rate%, teacher%, initial final delta residual',fmt(a.values()))
def ci(label,z,b):
    x=m(z);e=4.5*stdev(z)/math.sqrt(len(z))
    print(label,len(z),'%.3f [%.3f,%.3f]'%(x,x-e,x+e),'지지' if x-e>b else '기각' if x+e<=b else '미결')
def adv(x,y):return 100 if x>y else 0 if x<y else 50
q=[];ds=[];missing=0
for i in ref:
    s=[r for r in t[i] if r[0][0]=='s']
    q.append([m(fn(*r[1:]) for r in s) for fn in [
        lambda x,y,*v:adv(x,y),lambda x,y,u,v,*w:adv(u,v),lambda x,*v:x,lambda x,y,*v:y,
        lambda x,y,u,*v:u,lambda x,y,u,v,*w:v,lambda x,*v:100*(x>=-.15)]])
    p=[[r[5] for r in t[i] if r[0][0]==k and r[5]>=0] for k in 's1']
    missing+=sum(r[5]<0 for r in t[i] if r[0][0] in 's1')
    if all(p):ds.append([m(p[0]),m(p[1])])
print('silent margin win%, sum win%, margins y/n, sums y/n, y within .15%',fmt(q))
for j in range(2):ci('AB'[j],[r[j] for r in q],55)
print('SD silent/hit missing',fmt(ds),missing)
ci('C',[x-y for x,y in ds],.5)
def score(z):
    h,w,s,d=[100*z.count(k)/len(z) for k in '10st']
    return [h,w,s,d,h-w]
def compare(pairs):
    ci('S gain',[score(v)[4]-score(u)[4] for u,v in pairs],5)
    ci('silence drop',[score(u)[2]-score(v)[2] for u,v in pairs],10)
print('mode hit wrong silent tie S | s->1,0,s,t | 1 lost')
for j,k in enumerate('normal minus05 minus15 minus30 zero noFast gain10 replay sync27 peak reverse flat'.split()):
    pairs=[(ref[i],''.join(r[0][j] for r in t[i])) for i in ref]
    z=''.join(b for u,v in pairs for a0,b in zip(u,v) if a0=='s')
    print(k,fmt(score(v) for u,v in pairs),[z.count(c) for c in '10st'],sum(x=='1' and y!='1' for u,v in pairs for x,y in zip(u,v)))
    if j not in (0,7):compare(pairs)
print('continuous fixed block hit wrong silent tie S outside/episode inside/episode adapt')
for k in range(4):
    for f in [0,1]:
        print(f,k,fmt(score(l[i,f,k][0])+list(l[i,f,k][1:]) for i in ref))
compare([(l[i,1,3][0],l[i,0,3][0]) for i in ref])
