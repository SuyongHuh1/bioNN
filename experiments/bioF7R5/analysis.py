import csv
from collections import defaultdict
V=defaultdict(dict);H=defaultdict(dict);C='purity time time_sd to_right to_other active pair covered single combos threshold'.split()
for r in csv.DictReader(open('cases.csv')):
    V[r['arm'],r['world'],r['when'],r['task']][r['seed']]=100*float(r['right'])
    if r['world']=='mem' and r['pair']:
        for c in C:H[r['arm'],c][r['seed']]=float(r[c])
A=['new','sensitive','floor','both','pair3']
for a in('new','both'):V[a,'chain','all','late']={s:sum(V[a,'chain','all',f'step{k}'][s] for k in(4,5,6))/3 for s in V[a,'chain','all','step4']}
g=lambda *k:[V[k][s] for s in sorted(V[k])]
h=lambda a,c:[H[a,c][s] for s in sorted(H[a,c])]
M=lambda x:sum(x)/max(1,len(x))
def ci(x):n=len(x);m=sum(x)/n;return m,4.5*(sum((q-m)**2 for q in x)/(n-1)/n)**.5
print('외우기 %, 남는 세포를 껐을 때 % | 조합 세포 수, 덮은 조합/32, 순도, 켜지는 틱, 맞는 결과로 가는 세기, 다른 결과로 | 켜지는 남는 세포, 하나가 켜지는 조합')
for a in A:
    P=[s for s in H[a,'pair'] if H[a,'pair'][s]>0];q=lambda c:M([H[a,c][s] for s in P])
    print(f"{a:10s}{M(g(a,'mem','all','seen')):5.0f}{M(g(a,'mem','free_off','seen')):5.0f} |{M(h(a,'pair')):6.1f}{M(h(a,'covered')):6.1f}{q('purity'):6.2f}{q('time'):6.1f}{q('to_right'):7.3f}{q('to_other'):7.3f} |{M(h(a,'active')):6.1f}{M(h(a,'combos')):5.1f}   조합 세포가 있는 시드 {len(P)}")
print('\n차례로 배우기. 첫 묶음, 첫째~넷째 묶음을 배운 뒤 / 넷째 묶음 끝')
for a in A:print(f'{a:10s}',*(f"{M(g(a,'seq',w,'b1')):4.0f}" for w in('after1','after2','after3','all')),'/',f"{M(g(a,'seq','all','b4')):.0f}")
print('잇기 4~6째',{a:round(M(g(a,'chain','all','late'))) for a in('new','both')})
print('\n판정. 시드 평균이나 짝차 ±4.5 표준오차')
def J(n,x,op,t):
    m,e=ci(x);lo,hi=m-e,m+e;r=('지지' if lo>t else '기각' if hi<t else '미결') if op=='>' else ('지지' if hi<t else '기각' if lo>t else '미결');print(f'{n:42s}{m:7.2f} [{lo:.2f}, {hi:.2f}] {op} {t}  {r}')
d=lambda x,y:[p-q for p,q in zip(x,y)]
J('1 조합 세포 수 both',h('both','pair'),'>',8);J('1 조합 세포 수 new',h('new','pair'),'<',2);J('1 덮은 조합 both',h('both','covered'),'>',5)
J('2 조합 세포 수 sensitive',h('sensitive','pair'),'<',2);J('2 조합 세포 수 both - floor',d(h('both','pair'),h('floor','pair')),'>',0)
J('3 외우기 both - new',d(g('both','mem','all','seen'),g('new','mem','all','seen')),'<',15)
J('4 외우기 both: 끔 - 켬',d(g('both','mem','free_off','seen'),g('both','mem','all','seen')),'>',0)
J('4 외우기 pair3: 켬 - 끔',d(g('pair3','mem','all','seen'),g('pair3','mem','free_off','seen')),'>',5)
J('5 순도 pair3 - both',d(h('pair3','purity'),h('both','purity')),'>',.3)
J('5 맞는 결과로 가는 세기 pair3 - both',d(h('pair3','to_right'),h('both','to_right')),'>',.15)
J('6 첫 묶음 끝 both',g('both','seq','all','b1'),'<',40);J('7 잇기 4~6째 both',g('both','chain','all','late'),'>',60)
