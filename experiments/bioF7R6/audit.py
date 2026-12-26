# analysis.py와 코드를 나누지 않고 등록한 값을 다시 센다
import csv,math
D={}
for r in csv.DictReader(open('cases.csv')):
    k=(r['arm'],r['seed']);assert k not in D;D[k]=r
def v(a,c='right'):return {s:float(r[c] or 0) for (b,s),r in D.items() if b==a}
def ci(x):
    n=len(x);q=math.fsum(x)/n;h=4.5*math.sqrt(math.fsum((y-q)**2 for y in x)/(n-1)/n);return f'n={n} {q:.2f} [{q-h:.2f}, {q+h:.2f}]'
def d(a,b,c='right'):p,q=v(a,c),v(b,c);assert p.keys()==q.keys();return ci([p[s]-q[s] for s in p])
o=lambda a:ci(list(v(a).values()))
for n,x in (('1',d('pair3','none')),('2',d('pair3','impure_.1')),('2',d('impure_.1','none')),('3',d('pair3','impure_.03')),('4',d('pair3','jitter')),('5',d('self_inh','self','purity')),('6',d('q2_A4_x4','q2_A4_x1')),('6',o('q2_A4_x4')),('7',o('q2_A8_x4')),('8',o('cap_A8_x4')),('8',d('cap_A8_x4','cap_A8_x4_cut')),('9',d('cap_A8_x4','cap_A8_x1')),('10',o('cap_A4_x4'))):print(n,x)
