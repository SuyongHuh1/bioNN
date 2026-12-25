import csv
from collections import defaultdict
V=defaultdict(dict);dead=defaultdict(set)
for r in csv.DictReader(open('cases.csv')):
    V[r['arm'],r['world'],r['when'],r['task']][r['seed']]=(100*float(r['right']),100*float(r['silent']))
    if r['limit']=='99999':dead[r['arm'],r['world']].add(r['seed'])
for a in('r2','slow_loss','loss_.25','loss_.5'):
    x=[V[a,'chain','all',f'step{k}'] for k in(4,5,6)];V[a,'chain','all','late']={s:(sum(v[s][0] for v in x)/3,sum(v[s][1] for v in x)/3) for s in x[0]}
g=lambda *k:[V[k][s][0] for s in sorted(V[k])]
def ci(x):n=len(x);m=sum(x)/n;return m,4.5*(sum((q-m)**2 for q in x)/(n-1)/n)**.5
print('맞힌 % / 침묵 %. 시드 평균')
for a in('r2','slow_loss','loss_.25','loss_.5'):
    print(a,' '.join(f"{w} {t} {sum(g(a,w,'all',t))/12:.0f}/{sum(v[1] for v in V[a,w,'all',t].values())/12:.0f}" for w,t in(('time','order'),('time','gap'),('time','length'),('chain','step1'),('chain','late'),('xor','seen'),('xor','new'),('both','seen'),('both','new'),('halves','seen'),('halves','new'),('mem','seen')) if (a,w,'all',t) in V),'| 폭주',{w:len(v) for (b,w),v in dead.items() if b==a})
print('\n차례로 배우기. 줄: 묶음, 칸: 첫째~넷째 묶음을 배운 뒤')
for a in('r2','slow_loss'):
    for b in range(1,5):print(f'{a:10s} 묶음 {b}',*(f"{sum(g(a,'seq',w,f'b{b}'))/12:4.0f}" if (a,'seq',w,f'b{b}') in V else '   -' for w in('after1','after2','after3','all')))
print('\n판정. 시드 평균이나 짝차 ±4.5 표준오차')
def J(n,x,op,t):
    m,h=ci(x);lo,hi=m-h,m+h;r=('지지' if lo>t else '기각' if hi<t else '미결') if op=='>' else ('지지' if hi<t else '기각' if lo>t else '미결');print(f'{n:42s}{m:6.1f} [{lo:.1f}, {hi:.1f}] {op} {t}  {r}')
S='slow_loss';A='all';d=lambda x,y:[p-q for p,q in zip(x,y)]
J('1 r2 halves 처음',g('r2','halves',A,'new'),'<',30)
J('2 slow_loss halves 처음',g(S,'halves',A,'new'),'>',60);J('2 slow_loss halves 겪음 - 처음',d(g(S,'halves',A,'seen'),g(S,'halves',A,'new')),'<',15)
for a in('r2',S):J(f'3 {a} xor 처음',g(a,'xor',A,'new'),'<',40)
J('4 slow_loss both 처음',g(S,'both',A,'new'),'<',20)
for a in('r2',S):J(f'5 {a} 외우기 32',g(a,'mem',A,'seen'),'<',70)
for a in('r2',S):J(f'6 {a} 첫 묶음: 바로 뒤 - 끝',d(g(a,'seq','after1','b1'),g(a,'seq',A,'b1')),'>',20)
J('7 slow_loss 순서',g(S,'time',A,'order'),'>',90);J('7 slow_loss 간격',g(S,'time',A,'gap'),'>',90);J('7 slow_loss 잇기 4~6째',g(S,'chain',A,'late'),'>',60)
for a in('loss_.25','loss_.5'):J(f'8 {a} halves 처음',g(a,'halves',A,'new'),'>',40)
