import glob,statistics as st
from collections import Counter
m=st.mean
d={};bad=set();tables={}
for row in open('raw.txt'):
    z=row.split()
    if len(z)==3:
        i,t,k=z;i=int(i)
        assert tables.setdefault(i,t)==t
    elif z==['burst']:bad.add(k)
    else:
        g,r,a,o,b,h=z
        key=i,k,int(g),int(r)
        assert key not in d and len(a)==16 and set(a)<=set('01st')
        d[key]=(a,int(o),int(b),float(h))
n=0
for file in sorted(glob.glob('../bioF7Q3Relay5/raw.part.a?')):
    for line in open(file):
        z=line.split()
        if z[0]!='L' or int(z[1])>=384016 or z[2]!='0':continue
        _,i,f,j,a,o,b,h=z
        rows=[d[int(i),'Q',100,10*int(j)+r] for r in range(1,11)]
        assert ''.join(v[0] for v in rows)==a
        assert sum(v[1] for v in rows)==int(o) and sum(v[2] for v in rows)==int(b)
        assert abs(rows[-1][3]-float(h))<1e-7
        n+=len(a)
assert n==10240
print('Relay5 checks',n,'burst',bad)
ids=range(385000,385016);gaps=[60,100,250]
assert sorted(Counter(tables[i] for i in ids).values())==[2]*8
def get(i,k,g,period='end'):
    lo,hi={'early':(1,10),'end':(31,40),'time':(2400//g-4,2400//g)}[period]
    if period=='time' and g==250:lo,hi=6,10
    rows=[d[i,k,g,r] for r in range(lo,hi+1)]
    a=''.join(x[0] for x in rows)
    h,w,s,t=[100*a.count(c)/len(a) for c in '10st']
    o=sum(x[1] for x in rows)/len(a)
    return h,w,s,t,h-w,o,rows[-1][3],100*o/(g-10)
def ci(name,v,b,less=False):
    x=m(v);e=4.5*st.stdev(v)/4
    state='yes' if x+e<b else 'no' if x-e>=b else '?'
    if not less:state='yes' if x-e>b else 'no' if x+e<=b else '?'
    print(name,'%.3f [%.3f,%.3f]'%(x,x-e,x+e),state)
for k in ['Q','QP','R19','R0','R26']:
    if k in bad:continue
    print(k,'gap period hit wrong silent tie S outside adapt outside/100ticks')
    for g in gaps:
        for p in ('early','time','end'):
            print(g,p,*['%.3f'%m(x) for x in zip(*(get(i,k,g,p) for i in ids))])
        if k in ['QP','R19']:
            for ix,b in [(0,60),(1,20),(5,1)]:
                ci(['hit','wrong','out'][min(ix,2)],[get(i,k,g)[ix] for i in ids],b,ix>0)
if 'Q' not in bad:
    for j,b in [(1,10),(5,1)]:ci('Q250-60 '+str(j),[get(i,'Q',250)[j]-get(i,'Q',60)[j] for i in ids],b)
for k,c in [('QP','Q'),('R19','Q'),('R19','R0')]:
    if not bad.intersection([k,c]):ci(k+'-'+c,[m(get(i,k,g)[4]-get(i,c,g)[4] for g in gaps) for i in ids],5)
