import csv,statistics as st
from collections import defaultdict
def delta(x,y):
 a=[(u-v)*100 for u,v in zip(x,y)]
 return '%.2f±%.2f'%(st.mean(a),1.96*st.stdev(a)/len(a)**.5)
for file,start in [('raw',26501),('follow',27001)]:
 d=defaultdict(list)
 for row in csv.reader(open(file+'.csv')):
    s,m,*v=map(int,row)
    assert s==start+len(d[m])
    if file=='raw':
        val=[v[7].bit_count()/12,v[9]/4]
    else:
        full,e,c,mask,f,a=v[:6]
        val=[full/128,e/96,c/72,mask.bit_count()/24,f/8,a/8]
    e,r,f,mask=v[-4:]
    val+=[e/126,r/21,f/21,mask.bit_count()/21,(mask&127).bit_count()/7,(mask>>14).bit_count()/7]
    assert all(0<=x<=1 for x in val)
    d[m].append(val)
 print(file,'novel all' if file=='raw' else 'full event carry novel final all','lap2: event rel final all first7 last7')
 assert len(d)==(7 if file=='raw' else 4)
 for m,rows in d.items():
    assert len(rows)==500
    print(m,*['%.2f'%(100*st.mean(x)) for x in zip(*rows)])
 for m,b in [(-2,0),(-2,48),(-2,-3 if file=='follow' else -1)]:
    print(m,'vs',b,*[delta(x,y) for x,y in zip(zip(*d[m]),zip(*d[b]))])
