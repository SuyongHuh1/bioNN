# analysis.py와 코드를 나누지 않고 등록한 값을 다시 센다
import csv,math
D={}
for r in csv.DictReader(open('cases.csv')):
    k=(r['arm'],int(r['A']),int(r['seed']));assert k not in D;D[k]=r
S=sorted({k[2] for k in D});assert len(S)==16
v=lambda a,A,c='right':[float(D[a,A,s][c]) for s in S]
def ci(x):
    n=len(x);q=math.fsum(x)/n;h=4.5*math.sqrt(math.fsum((y-q)**2 for y in x)/(n-1)/n);return f'{q:.2f} [{q-h:.2f}, {q+h:.2f}]'
d=lambda a,b,A:[p-q for p,q in zip(v(a,A),v(b,A))]
print(1,ci(v('self',8)),ci([(x+y+z)/3 for x,y,z in zip(d('self','fixed',2),d('self','fixed',4),d('self','fixed',8))]))
print(2,ci(v('fixed',8,'decode')),ci(v('fixed',8,'ratio')));print(3,ci(v('low',8,'ratio')),ci(v('low',8,'learned_sum')));print(4,ci(v('low',8)),ci(v('low_self',8)))
print(5,*[ci(v('two',A)) for A in(4,6,8)],ci(d('two','fixed',8)),ci(d('two','low',8)));print(6,ci(d('two','two_cut',8)));print(7,ci(d('two','two_oldrule',8)));print(8,ci(v('two',2)))
a=[D['two',A,s] for A in(4,6,8) for s in S];print('two가 대답한 것 가운데 맞은 것 % (침묵은 50으로 셌으므로 되돌림)',[round(100*sum(float(D['two',A,s]['right'])-float(D['two',A,s]['silent'])/2 for s in S)/sum(100-float(D['two',A,s]['silent']) for s in S)) for A in(2,4,6,8)])
