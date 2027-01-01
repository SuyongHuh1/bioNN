import csv,statistics as st
from collections import defaultdict
def fmt(v):return ' '.join('%.2f'%x for x in v)
def show(d):
 for a,b in d.items():
    assert set(b)==set(range(32401,32501))
    print(a,fmt(map(st.mean,zip(*b.values()))))
def delta(d,a,b,indices):
 for k in indices:
    x=[v[k]-d[b][i][k] for i,v in d[a].items()]
    m=st.mean(x);h=1.984*st.stdev(x)/10
    print(a,b,k,fmt([m,m-h,m+h]))
def mixed(file):
 d=defaultdict(dict)
 for s,o,t,*row in csv.reader(open(file)):
    n,p,k,m,e,r,f,w,l,q,h,a,b,c,z=map(int,row)
    assert int(s) not in d[t] and int(o)==2
    d[t][int(s)]=[100*m.bit_count()/24,100*l/24,100*e/6,100*r,100*f,100*w,100*(b==c==int(p>688)),100*z,100*(w and m.bit_count()>=18)]
 print('mixed num numberTo1 event relation end walk BCboth warm joint')
 show(d);return d
if __name__=='__main__':
 d=mixed('mixed.csv')
 assert len(d)==6
 delta(d,'5','0',[0,3,6,7]);delta(d,'5','S',[6,7])
 rows=defaultdict(list)
 for s,n,a,t,*r in csv.reader(open('cycles.csv')):
    rows[int(n),a,int(t),int(s)].append(list(map(int,r)))
 d=defaultdict(dict)
 for (n,a,t,s),g in rows.items():
    assert len(g)==n and all(sum(r[15:])==1376 for r in g)
    i,base,count,used,nz,sat=g[0][:6]
    assert count==used and count<=4 and all(r[1:6]==g[0][1:6] for r in g)
    def rate(j):return 100*st.mean(r[j] for r in g)
    d[n,a,t][s]=[base,count,used,100*(count==n),nz,sat,100*(len(set(r[6] for r in g))==n),100*st.mean(r[8]==r[9]==r[6] for r in g),rate(10)/6,rate(11),rate(12),rate(13),rate(14),100*all(r[13] for r in g),100*all(r[14] for r in g)]
 assert len(d)==22
 print('n arm ticks base final used exact% nz sat separated BCboth event rel end walk warm allwalk allwarm')
 show(d)
 for a in 'GF':
    delta(d,(2,a,5),(2,a,0),[7,9,12,13])
