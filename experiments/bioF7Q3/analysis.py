import csv,math
from collections import defaultdict
V=defaultdict(dict);S=defaultdict(list);Y=defaultdict(list);bad=defaultdict(int)
for r in csv.DictReader(open('cases.csv')):
    k=r['arm']+('_new' if r['part']=='new' else '');V[k][r['seed']]=100*float(r['acc']);S[k].append(100*float(r['silent']));bad[k]+=r['limit']=='99999'
    if r['own_total']:Y[k].append([float(r[c]) for c in('outcome_cells','own_combos','other_combos','own_total')])
def ci(x,d=1):
    x=list(x);n=len(x);a=sum(x)/n;h=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return f'{a:5.{d}f} [{a-h:.{d}f}, {a+h:.{d}f}]'
D=lambda p,q:ci(V[p][s]-V[q][s] for s in V[p])
print('맞힌 %. 시드 평균 ±4.5 표준오차 | 침묵, 폭주 | 켜지는 결과 세포, 맡은 제 조합, 남의 조합, 제 조합 모두')
for k in V:print(f'{k:12s}',ci(V[k].values()),f'| {sum(S[k])/len(S[k]):3.0f} {bad[k]} |',*(f'{sum(c)/len(c):.2f}' for c in zip(*Y[k])))
print('등록한 비교')
print('1',ci(V['8x4_s96'].values()),'| s96-s24',D('8x4_s96','8x4_s24'))
print('2',*(k+ci(V[k].values()) for k in('4x2','4x4','8x4')))
print('3 cutAY',ci(V['4x4_cutAY'].values()),'cutBY',ci(V['4x4_cutBY'].values()),'4x4-cutAB',D('4x4','4x4_cutAB'))
print('4 맡은 제 조합/8',ci((y[1] for y in Y['4x4']),2))
print('5 new-old',D('4x4_new','4x4'))
print('6',ci(V['mem32_s96'].values()));print('7',ci(V['8x8_s96'].values()));print('8',ci(V['xor32_new'].values()))
