# analysis.py와 코드를 나누지 않고 등록한 값을 다시 센다
import csv,math
D={}
for r in csv.DictReader(open('cases.csv')):
    k=(r['world'],r['arm'],int(r['A']),r['task'],int(r['seed']));assert k not in D;D[k]=r
def v(w,a,A=0,t='right',c='right'):x=sorted((k[4],float(r[c])) for k,r in D.items() if k[:4]==(w,a,A,t));return dict(x)
def ci(x):
    x=list(x);n=len(x);q=math.fsum(x)/n;h=4.5*math.sqrt(math.fsum((y-q)**2 for y in x)/(n-1)/n);return f'{q:.1f} [{q-h:.1f}, {q+h:.1f}]'
P=v('xor','pass',8)
def d(a):q=v('xor',a,8);assert q.keys()==P.keys();return ci(P[s]-q[s] for s in P)
print(1,*[ci(v('xor','pass',A).values()) for A in(2,4,6,8)]);print(2,*[ci(v('xor','pass',A).values()) for A in(3,5,12)])
a,b=v('xor','pass',8,c='packet'),v('xor','pass',2,c='packet');print(3,ci(100*a[s]/b[s] for s in a),'(%)')
for n,x in((4,'strong'),(5,'same_delay'),(6,'no_expect'),(6,'cut'),(7,'target'),(8,'slow_inh')):print(n,'pass -',x,d(x))
V=sorted({k[1] for k in D if k[0]=='vary'});M=lambda a,A:sum(v('vary',a,A).values())/8
print(9,sum(M(a,4)>70 and M(a,8)>70 for a in V),'/',len(V),'안 되는 것',[a for a in V if not(M(a,4)>70 and M(a,8)>70)])
print(10,ci(v('mem32','pass',0,'seen').values()));c=[v('chain','pass',0,f'step{i}') for i in(4,5,6)];print(11,ci(v('xor32','pass',0,'new').values()),ci(sum(x[s] for x in c)/3 for s in c[0]),ci(v('seq32','pass',0,'all.b1').values()));print(12,ci(v('time','pass',0,'order').values()),ci(v('time','pass',0,'gap').values()))
z=lambda q,s:100*(q-s/2)/(100-s)
print('대답한 것 가운데 맞은 것 %',{A:round(z(sum(v('xor','pass',A).values())/16,sum(v('xor','pass',A,c='silent').values())/16)) for A in(2,3,4,5,6,8,12)},'외우기',round(100*sum(v('mem32','pass',0,'seen').values())/sum(100-x for x in v('mem32','pass',0,'seen','silent').values())))
