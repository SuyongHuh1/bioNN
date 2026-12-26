import csv,math,json
from collections import defaultdict
K=json.load(open('arms.json'));V=defaultdict(dict);Y=defaultdict(list);bad=defaultdict(int)
for r in csv.DictReader(open('cases.csv')):
    k=r['arm']+('/new' if r['part']=='new' else '');V[k][r['seed']]=100*float(r['acc']);bad[k]+=r['limit']=='99999';Y[k].append([float(r[c]) for c in('silent','cells','own','other','own_total','rect_share','rect_fill','rect_random')])
def ci(x,d=1):
    x=list(x);n=len(x);a=sum(x)/n;h=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return f'{a:5.{d}f} [{a-h:.{d}f}, {a+h:.{d}f}]'
D=lambda p,q:ci(V[p][s]-V[q][s] for s in V[p])
C=lambda k,s:(V[k][s]-100/K['arms'][k][0])/(1-1/K['arms'][k][0])
print('맞힌 %, 시드 평균 ±4.5 표준오차 | 폭주 | 침묵, 무리마다 켜지는 결과 세포, 제 조합, 남의 조합, 제 조합 모두, 네모인 세포의 몫, 네모를 채운 정도, 아무렇게나일 때')
for k in V:print(f'{k:14s}',ci(V[k].values()),f'| {bad[k]} |',*(f'{sum(c)/len(c):.2f}' for c in zip(*Y[k])))
print('찍기를 뺀 점수(찍기 0, 만점 100)',*(k+ci(C(k,s) for s in V[k]) for k in('rnd2','rnd4','rnd8','blk2','blk4','blk8')))
print('1a rnd2-rnd8 (찍기 뺀)',ci(C('rnd2',s)-C('rnd8',s) for s in V['rnd2']));print('1b low-rnd8',D('rnd8_low','rnd8'))
print('2 blk8-rnd8',D('blk8','rnd8'),'blk8',ci(V['blk8'].values()))
print('3 채운 정도 - 아무렇게나, rnd8',ci((y[6]-y[7] for y in Y['rnd8']),3))
print('4 s96-s48 rnd8',D('rnd8_s96','rnd8'));print('5 blk8 처음',ci(V['blk8_hold/new'].values()),'| rnd8 처음',ci(V['rnd8_hold/new'].values()));print('6 blk4-rnd4',D('blk4','rnd4'))
