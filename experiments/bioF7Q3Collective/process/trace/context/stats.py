import csv,statistics as st
from collections import defaultdict
def fmt(x):return ' '.join('%.2f'%v for v in x)
def ci(a,b,j):
 d=[v[j]-b[i][j] for i,v in a.items()]
 m=st.mean(d);h=1.984*st.stdev(d)/10
 return fmt([m,m-h,m+h])
D=defaultdict(dict)
for row in csv.reader(open('growth.csv')):
 i,n,a,b,y,e,r,t,m,o,w,u,k,c,first,sat,*rest=map(int,row)
 assert i not in D[a] and n==21 and 48<=w<=a//10*48
 D[a][i]=[100*b.bit_count()/24,100*y.bit_count()/24,100*e/126,100*r/21,100*t/21,100*m.bit_count()/21,100*o,w,u,k,100*(first==1),first,sat,100*(w==a//10*48)]
print('cap+threshold pre num ev rel end walk same alloc used nz step1% step sat atcap%')
seeds=set(range(32101,32201))
assert len(D)==7
for a,d in D.items():
 assert set(d)==seeds
 print(a,fmt(map(st.mean,zip(*d.values()))))
for a,b in [(42,22),(44,42)]:
 print(a,b,'num',ci(D[a],D[b],1),'walk',ci(D[a],D[b],5))
E=defaultdict(dict)
for s,j,a,*z in csv.reader(open('equal.csv')):
 i=int(s);block,num,ev,rel,end,walk,alln,match,hits,p=map(int,z)
 assert match>0 and 0<=hits<=match and i not in E[j,a]
 E[j,a][i]=[100*block,100*num/24,100*ev/6,100*rel,100*end,100*walk,100*alln/24,100*hits/match,100*p,50*(hits/match+p)]
for j in '01':
 print('reverse',j,'conflict num ev rel end walk selectN selectMatchedN selectP balancedMatched')
 for (k,a),d in E.items():
    if j!=k:continue
    assert set(d)==seeds
    print(a,fmt(map(st.mean,zip(*d.values()))) if a not in 'WG' else fmt(list(map(st.mean,zip(*d.values())))[:6]))
 for b in 'LS':
    print('H minus',b,'balanced',ci(E[j,'H'],E[j,b],9))
 for i in seeds:
    if E[j,'G'][i][0]==0:assert E[j,'G'][i][:6]==E[j,'W'][i][:6]
    assert E[j,'O'][i][9]==100 and E[j,'Z'][i][9]==E[j,'C'][i][9]==50
print('Exploratory matched last input')
M=defaultdict(dict)
for s,j,a,*z in csv.reader(open('more.csv')):
 i=int(s);block,num,ev,rel,end,walk,alln,match,hits,p=map(int,z)
 assert i not in M[j,a] and match>0
 M[j,a][i]=[100*num/24,100*ev/6,100*rel,100*end,100*walk,100*hits/match,100*p,50*(hits/match+p)]
for j in '01':
 print('reverse',j,'num ev rel end walk matchedN selectP balanced')
 for a in 'LHRTKJ':
    d=M[j,a];assert set(d)==seeds
    print(a,fmt(map(st.mean,zip(*d.values()))))
 for a in 'LJTK':
    print('R minus',a,ci(M[j,'R'],M[j,a],7))
 assert all(v[7]==50 for v in M[j,'L'].values())
