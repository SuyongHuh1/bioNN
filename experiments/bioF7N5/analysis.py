import csv,math
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list));L=defaultdict(list)
for r in csv.DictReader(open('cases.csv')):
    if r['limit']!='256':continue
    for c in'ab':V[r['arm'],r['world'],c][r['seed']].append(100*float(r[c]))
    V[r['arm'],r['world'],'th'][r['seed']].append(float(r['threshold']))
    L[r['arm'],r['world']].append([float(r[k]) for k in('link_same','link_other','threshold','recalled')])
P=lambda a,k,c:{s:sum(v)/len(v) for s,v in V[a,k,c].items()}
def ci(x,d=1):
    x=list(x);n=len(x);a=sum(x)/n;h=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return f'{a:6.{d}f} [{a-h:.{d}f}, {a+h:.{d}f}]'
D=lambda p,q,k,c:[P(p,k,c)[s]-P(q,k,c)[s] for s in P(q,k,c)]
A=['fixed_.2','fixed_.4','fixed_.6','move_.2','move_.6','move_soft','slow_fixed_.4','slow_move_.6']
print('256회, 통째로 맞힌 %. 시드 평균 ±4.5 표준오차. a 겪은 것(proc8은 다음 한 장면), b 처음 보는 조합(proc8은 혼자 끝까지)')
for k,c in[('xor','a'),('xor','b'),('both','a'),('both','b'),('mem','a'),('proc8','a'),('proc8','b')]:
    for a in A:
        if (a,k,c) in V:print(f'{k:5s} {c} {a:13s}',ci(P(a,k,c).values()))
print('이어진 세기 같은 무리, 다른 무리, 마지막 문턱, 한 사건에 떠오른 수')
for (a,w),v in L.items():print(f'{a:13s} {w:5s}',*(f'{sum(x)/len(x):.4f}' for x in zip(*v)))
print('등록한 비교')
print('1 문턱 차이 move .2 - .6',*(w+ci(D('move_.2','move_.6',w,'th'),4) for w in('xor','both')))
print('2 move .2 - .6',*(w+ci(D('move_.2','move_.6',w,'b')) for w in('xor','both')))
print('3 both fixed .4-.2',ci(D('fixed_.4','fixed_.2','both','b')),'.4-.6',ci(D('fixed_.4','fixed_.6','both','b')))
print('4 move .6 - fixed .4',*(w+ci(D('move_.6','fixed_.4',w,'b')) for w in('xor','both')))
print('5 slow move - slow fixed, both',ci(D('slow_move_.6','slow_fixed_.4','both','b')),'| 참고 xor',ci(D('slow_move_.6','slow_fixed_.4','xor','b')))
print('6 move .6 - fixed .4 mem',ci(D('move_.6','fixed_.4','mem','a')),'proc8 혼자',ci(D('move_.6','fixed_.4','proc8','b')))
print('7 xor move .6',ci(P('move_.6','xor','b').values()))
print('참고 soft - move .6',*(w+ci(D('move_soft','move_.6',w,'b')) for w in('xor','both')))
print('참고 xor fixed .4-.2',ci(D('fixed_.4','fixed_.2','xor','b')),'.4-.6',ci(D('fixed_.4','fixed_.6','xor','b')))
