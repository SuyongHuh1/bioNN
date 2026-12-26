import sys;sys.path.insert(0,'../bioF7E4')
from analysis import *
OLD=['N1','N2','time','give','mix']
for p in('../bioF7E4/cases.csv','../bioF7T3/cases.csv','../bioF7T4/cases.csv'):load(p)
for k in list(V):
    if k[0] not in OLD:V.pop(k)
load(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')
W9=[w for w in WS if w not in('xor','both')]
print('256회, 시드 여덟 평균 [±4.5 표준오차] %. N1, N2, give(T3), mix(T4)는 같은 시드의 앞선 값');table(['N1','N2','give','mix','one'],W9)
print('\n바꾼 것');[print(w,k,'  '.join(f'{c} {f(ci(P(c,w,k).values()))}' for c in('one','loud','weak','give','t3_loud','t3_small') if P(c,w,k))) for w,k in(('proc24','b'),('proc24','a'),('order8','a'))]
print('\n판정')
judge(1,'긴 과정 24개 혼자 one',P('one','proc24','b').values(),50);judge(1,'긴 과정 24개 혼자 one-T4',D('one','mix','proc24','b'),30)
judge(2,'order8 one',P('one','order8').values(),65);judge(2,'order8 one-T3',D('one','give','order8'),40)
for w in('mem','seqblock1','wait26','order4','vary6'):judge(3,w+' one-T4',D('one','mix',w),-10)
judge(4,'8장면 과정 혼자 one',P('one','proc8','b').values(),70)
judge(5,'긴 과정 혼자 loud-one',D('loud','one','proc24','b'),-20,0);judge(5,'긴 과정 혼자 weak-one',D('weak','one','proc24','b'),0,0)
judge(6,'긴 과정 혼자 t3_loud-T3',D('t3_loud','give','proc24','b'),-50,0)
d=D('t3_small','give','proc24','b');judge(6,'긴 과정 혼자 t3_small-T3',d,0,0);judge(6,'긴 과정 혼자 t3_small-T3',d,-50)
print('\n보조');[print(w,k,'one-N1',f(ci(D('one','N1',w,k))),'one-T4',f(ci(D('one','mix',w,k))),'one-T3',f(ci(D('one','give',w,k)))) for w,k in [(w,'a') for w in W9]+[('proc8','b'),('proc24','b')]]
print('order8 loud-one',f(ci(D('loud','one','order8'))),'weak-one',f(ci(D('weak','one','order8'))))
print('쓰인 세포, 굳은 연결',{w:tuple(round(sum(q[i] for q in Z['one',w])/len(Z['one',w])) for i in(0,1)) for w in('mem','order8','proc8','proc24')})
