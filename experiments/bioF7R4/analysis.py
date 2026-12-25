import csv
from collections import defaultdict
V=defaultdict(dict);dead=defaultdict(set);H=defaultdict(dict)
for r in csv.DictReader(open('cases.csv')):
    V[r['arm'],r['world'],r['when'],r['task']][r['seed']]=(100*float(r['right']),100*float(r['silent']))
    if r['limit']=='99999':dead[r['arm'],r['world']].add(r['seed'])
    if r['free_cells']:H[r['arm'],r['world']][r['seed']]=(float(r['free_cells']),float(r['free_combos']))
A=['old','old_sparse','old_pair','new','new_sparse','new_pair']
for a in('old','new'):
    x=[V[a,'chain','all',f'step{k}'] for k in(4,5,6)];V[a,'chain','all','late']={s:(sum(v[s][0] for v in x)/3,sum(v[s][1] for v in x)/3) for s in x[0]}
g=lambda a,w,t,k='all':[V[a,w,k,t][s][0] for s in sorted(V[a,w,k,t])]
def ci(x):n=len(x);m=sum(x)/n;return m,4.5*(sum((q-m)**2 for q in x)/(n-1)/n)**.5
print('맞힌 % / 침묵 %. 시드 평균. 끝은 xor와 외우기에서 켜지는 남는 세포 수 x 한 세포가 켜지는 조합 수(조합 세포를 넣은 회로는 그것을 포함)')
for a in A:print(f'{a:11s}',' '.join(f"{w} {t} {sum(g(a,w,t))/12:.0f}/{sum(v[1] for v in V[a,w,'all',t].values())/12:.0f}" for w,t in(('xor','seen'),('xor','new'),('halves','seen'),('halves','new'),('mem','seen'),('time','order'),('time','gap'),('time','length'),('chain','step1'),('chain','late')) if (a,w,'all',t) in V),'|',' '.join(f"{w}:{sum(v[0] for v in H[a,w].values())/12:.0f}x{sum(v[1] for v in H[a,w].values())/12:.1f}" for w in('xor','mem')),'폭주',{w:len(v) for (b,w),v in dead.items() if b==a})
print('\n차례로 배우기. 줄: 묶음, 칸: 첫째~넷째 묶음을 배운 뒤')
for a in A:
    for b in range(1,5):print(f'{a:11s} 묶음 {b}',*(f"{sum(g(a,'seq',f'b{b}',w))/12:4.0f}" if (a,'seq',w,f'b{b}') in V else '   -' for w in('after1','after2','after3','all')))
print('\n판정. 시드 평균이나 짝차 ±4.5 표준오차')
def J(n,x,op,t):
    m,h=ci(x);lo,hi=m-h,m+h;r=('지지' if lo>t else '기각' if hi<t else '미결') if op=='>' else ('지지' if hi<t else '기각' if lo>t else '미결');print(f'{n:44s}{m:6.1f} [{lo:.1f}, {hi:.1f}] {op} {t}  {r}')
d=lambda a,b,w,t:[x-y for x,y in zip(g(a,w,t),g(b,w,t))]
for a in('old_sparse','new_sparse'):J(f'1 {a} xor 처음',g(a,'xor','new'),'<',50);J(f'1 {a} 첫 묶음 끝',g(a,'seq','b1'),'<',30)
J('2 new halves 처음',g('new','halves','new'),'>',60);J('2 halves 처음 new - old',d('new','old','halves','new'),'>',0)
J('3 old_pair 첫 묶음 끝',g('old_pair','seq','b1'),'<',30)
J('4 첫 묶음 끝 new_pair - old_pair',d('new_pair','old_pair','seq','b1'),'>',15);J('4 첫 묶음 끝 new_pair - new',d('new_pair','new','seq','b1'),'>',5)
J('5 외우기 new_pair',g('new_pair','mem','seen'),'>',65);J('5 외우기 new_pair - old_pair',d('new_pair','old_pair','mem','seen'),'>',5);J('5 외우기 new_pair - new',d('new_pair','new','mem','seen'),'>',15)
J('6 new_pair xor 처음',g('new_pair','xor','new'),'<',40)
J('7 new 순서',g('new','time','order'),'>',90);J('7 new 간격',g('new','time','gap'),'>',80);J('7 new 잇기 4~6째',g('new','chain','late'),'>',70)
