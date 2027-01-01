import csv,statistics as st,sys
from collections import defaultdict
d=defaultdict(dict)
for row in csv.reader(open(sys.argv[1] if len(sys.argv)>1 else 'raw.csv')):
 s,m,*v=map(int,row)
 data=[]
 for j,n in [(0,12),(5,112)]:
    ev,c,mask,f,a=v[j:j+5]
    data.extend([ev/n,c/36,mask.bit_count()/12,f/4,a/4,float(mask&7==7)])
 for j in [10,14]:
    ev,r,f,mask=v[j:j+4]
    data.extend([ev/126,r/21,f/21,mask.bit_count()/21,(mask&127).bit_count()/7,(mask>>14).bit_count()/7])
 assert s not in d[m] and all(0<=x<=1 for x in data)
 d[m][s]=data
def delta(m,b,j):
 a=[100*(d[m][i][j]-d[b][i][j]) for i in d[m]]
 return '%.2f±%.2f'%(st.mean(a),1.96*st.stdev(a)/len(a)**.5)
for start in range(0,24,6):
 print(['small','rich','lap1','lap2'][start//6], 'ev carry novel final all nine' if start<12 else 'ev relation final all first7 last7')
 for m,g in d.items():
    assert set(g)==set(d[0])
    print(m,*['%.2f'%(100*st.mean(xs)) for xs in list(zip(*g.values()))[start:start+6]])
print('pp vs K: small novel, rich novel, rich all, lap1 all, lap2 all, first7, last7')
for m in d:print(m,*[delta(m,0,j) for j in (2,8,10,15,21,22,23)])
