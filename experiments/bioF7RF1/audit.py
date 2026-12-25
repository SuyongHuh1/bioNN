# analysis.py와 코드를 나누지 않고 등록한 값을 다시 센다
import csv,math
R=list(csv.DictReader(open('cases.csv')))
def g(a,w,t):return [100*float(r['right']) for r in sorted((r for r in R if (r['arm'],r['world'],r['task'])==(a,w,t)),key=lambda r:int(r['seed']))]
def ci(x):
    n=len(x);q=sum(x)/n;h=4.5*math.sqrt(sum((v-q)**2 for v in x)/(n-1))/math.sqrt(n);assert n==16;return f'{q:.1f} [{q-h:.1f}, {q+h:.1f}]'
d=lambda x,y:[a-b for a,b in zip(x,y)];F='fork'
c=lambda a:[sum(t)/3 for t in zip(*(g(a,'old2',f'step{k}') for k in(4,5,6)))]
print(*[ci(g(a,f'fork{k}',F)) for a in('r3','r4') for k in(3,4)],sep=' ; ')
print(ci(g('full','fork3',F)),ci(g('full','fork4',F)));print(*[ci(d(g('full','fork4',F),g(b,'fork4',F))) for b in('no_linger','wipe','no_expect')],sep=' ; ')
print(ci(d(g('full','fork3','free'),g('r3','fork3','free'))),ci(g('full','fork6',F)));print(ci(g('full','old1','order')),ci(g('full','old1','gap')),ci(d(c('full'),c('r3'))))
