from collections import Counter
from statistics import mean as m,stdev
ids=range(386000,386016)
d={};stats={};bad=set();tables={}
arms='Q QP QL QD R19 RO RT RM RI RF01 RF10 RF00 RP01 RP10 RP00 RL'.split()
for path in ['Q.txt','R.txt','lag.txt']:
    for line in open(path):
        z=line.split()
        if len(z)==3:
            i,t,k=z;i=int(i)
            assert tables.setdefault(i,t)==t
        elif z[0]=='stats':stats[i,k]=list(map(float,z[1:]))
        elif z[0]=='burst':bad.add(k)
        else:
            g,r,a,o,b,h=z;key=(i,k,int(g),int(r))
            assert key not in d and len(a)==16 and set(a)<=set('01st')
            d[key]=(a,int(o),int(b),float(h))
assert sorted(Counter(tables.values()).values())==[2]*8
def get(i,k,g):
    z=[d[i,k,g,r] for r in range(31,41)]
    a=''.join(x[0] for x in z)
    h,w,s,t=[a.count(c)*100/160 for c in '10st']
    return h,w,s,t,h-w,sum(x[1] for x in z)/160,sum(x[2] for x in z)/160
def ci(label,v,b=5,less=False):
    x=m(v);e=4.5*stdev(v)/4
    yes,no=(x+e<b,x-e>=b) if less else (x-e>b,x+e<=b)
    print(label,'%.3f [%.3f,%.3f]'%(x,x-e,x+e),'yes' if yes else 'no' if no else '?')
def gaps(k):return (60,100,250) if k.startswith('Q') else (100,)
def score(i,k):return m(get(i,k,g)[4] for g in gaps(k))
def contrast(label,pos,neg):
    if bad.intersection(pos+neg):print(label,'hold');return
    ci(label,[sum(score(i,k) for k in pos)-sum(score(i,k) for k in neg) for i in ids])
print('burst',sorted(bad))
print('arm gap hit wrong silent tie S outside inside')
for k in arms:
    if k in bad:continue
    for g in gaps(k):
        print(k,g,*['%.4f'%m(v) for v in zip(*(get(i,k,g) for i in ids))])
        if k in ['QL','QD']:
            for j,b in [(0,60),(1,20),(5,1)]:ci(['hit','wrong','out'][min(j,2)],[get(i,k,g)[j] for i in ids],b,j>0)
    if k.startswith('Q'):print(k,'mean S %.4f'%m(score(i,k) for i in ids))
for k in ['QL','QD']:
    for base in ['Q','QP']:contrast(k+'-'+base,[k],[base])
contrast('interaction A',['QP','Q'],['QL','QD'])
for k in ['RT','RM','RI','RL']:contrast('R19-'+k,['R19'],[k])
contrast('R19',['R19'],[])
for prefix in ['RF','RP']:
    for k in ['01','10']:contrast('R19-'+prefix+k,['R19'],[prefix+k])
    contrast('interaction '+prefix,['R19',prefix+'00'],[prefix+'01',prefix+'10'])
assert 'RO' not in bad and 'R19' not in bad
for i in ids:
    for r in range(1,41):assert d[i,'RO',100,r]==d[i,'R19',100,r]
print('RO matched 10240')
print('arm training spikes | computed e | applied e | beyond tape fraction | concurrent fraction | max abs tick sum error')
for k in arms[4:]:
    if k in bad:continue
    cols=list(zip(*(stats[i,k] for i in ids)))
    print(k,*['%.6f'%m(v) for v in cols[:-1]],max(cols[-1]))
