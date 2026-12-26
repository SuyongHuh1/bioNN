import csv,math,sys
from collections import defaultdict
V=defaultdict(dict);Z=defaultdict(dict);BU=defaultdict(int)
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')):
    k=r['circuit'],r['task'],r['part']
    if r['part']=='burst':BU[k[:2]]+=1
    else:V[k][r['seed']]=100*float(r['correct']);Z[k][r['seed']]=100*float(r['silent'])
def ci(x):
    x=list(x);n=len(x);a=sum(x)/n;s=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-s,a+s
f=lambda c:'%.1f [%.1f, %.1f]'%c
D=lambda a,b:[a[s]-b[s] for s in a if s in b]
def judge(n,t,x,z,up=1):
    c=ci(x);r='지지' if (c[1]>z if up else c[2]<z) else '기각' if (c[2]<z if up else c[1]>z) else '미결';print(f'{n} {t} {">" if up else "<"} {z}: {f(c)} {r}')
C=['R10','same16','same20','hear','send']
print('시드 16개, 맞힌 % 평균(침묵 %)');print(f"{'':24s}"+''.join(f'{c:>14s}' for c in C))
for t,p in [(t,p) for t,p in dict.fromkeys((k[1],k[2]) for k in V if k[0]=='R10') if p in('seen','new','fwd','rev','step1','step3','step6','g_overlap')]:
    print(f'{t+" "+p:24s}'+''.join(f"{sum(V[c,t,p].values())/16:10.0f} ({sum(Z[c,t,p].values())/16:.0f})" for c in C if V[c,t,p]))
for k in V:
    if k[0] in('echo','R10_late32'):print(*k,f(ci(V[k].values())),'침묵',f(ci(Z[k].values())))
print('폭주',dict(BU));print('\n판정')
for c in('hear','send'):judge(1,f'{c} g20 처음 보는 조합',V[c,'g20','new'].values(),60);judge(1,f'{c} path3',V[c,'path3','seen'].values(),60)
for c in('hear','send'):judge(2,f'g20 처음 보는 조합 {c}-R10',D(V[c,'g20','new'],V['R10','g20','new']),20)
judge(3,'g14 처음 보는 조합 same16-send',D(V['same16','g14','new'],V['send','g14','new']),-10)
judge(4,'chain 여섯째 same16-R10',D(V['same16','chain','step6'],V['R10','chain','step6']),-10,0)
judge(5,'R10 xor, 2틱 흔들림-없음',D(V['R10','jitter2','seen'],V['R10','xor','seen']),-10)
judge(6,'R10 xor, 절반 겹침-없음',D(V['R10','overlap50','seen'],V['R10','xor','seen']),-10,0)
for c in C:judge(6,f'{c} hold 처음 보는 조합',V[c,'hold','new'].values(),20,0)
judge(7,'echo late32 침묵',Z['echo','late32','seen'].values(),30,0);judge(7,'echo late32 맞힘',V['echo','late32','seen'].values(),60,0)
print('보조')
for t,p in(('g14','new'),('g20','new'),('path3','seen'),('chain','step6'),('xor','seen'),('late16','seen'),('noise','seen'),('overlap50','seen')):print(t,p,'  '.join(f"{c}-R10 {f(ci(D(V[c,t,p],V['R10',t,p])))}" for c in C[1:]))
