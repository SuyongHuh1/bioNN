import sys;sys.path.insert(0,'../bioF7E4')
from analysis import *
import csv as _c
for p in('../bioF7E4/cases.csv','../bioF7T3/cases.csv'):load(p)
OLD=['N1','N2','time','give'];
for k in list(V):
    if k[0] not in OLD:V.pop(k)
load(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')
print('256회, 시드 여덟 평균 [±4.5 표준오차] %. N1, N2, time(E4), give(T3)는 같은 시드의 앞선 값');table(OLD+['mix'],WS)
AB=['no_pair','no_wide','no_give','no_fresh','no_sure'];X=[('order8','a'),('proc8','b'),('seqblock1','a'),('seqblock4','a')]
print('\n하나씩 뺌');[print(w,k,'  '.join(f'{c} {f(ci(P(c,w,k).values()))}' for c in['mix']+AB)) for w,k in X]
print('mix와의 짝차');[print(w,k,'  '.join(f'{c} {f(ci(D(c,"mix",w,k)))}' for c in AB)) for w,k in X]
print('\n판정')
judge(1,'order8 mix-T3',D('mix','give','order8'),40);judge(1,'order8 mix-E4',D('mix','time','order8'),10);judge(1,'order8 mix-N1',D('mix','N1','order8'),0)
judge(2,'8장면 과정 혼자 mix-T3',D('mix','give','proc8','b'),-10);judge(2,'외우기 mix-T3',D('mix','give','mem'),-10)
judge(3,'첫 묶음 mix-N2',D('mix','N2','seqblock1'),0);judge(3,'마지막 묶음 mix-N2',D('mix','N2','seqblock4'),20)
judge(4,'16장면 과정 24개 혼자 mix-N1',D('mix','N1','proc24','b'),30)
judge(5,'order8 no_pair-mix',D('no_pair','mix','order8'),-15,0);judge(5,'8장면 과정 혼자 no_wide-mix',D('no_wide','mix','proc8','b'),-20,0)
for c in('no_give','no_fresh','no_sure'):judge(5,f'order8 {c}-mix',D(c,'mix','order8'),0,0)
print('\n보조');[print(w,'mix-N1',f(ci(D('mix','N1',w))),'mix-T3',f(ci(D('mix','give',w)))) for w in WS]
print('쓰인 세포, 굳은 연결',{w:tuple(round(sum(q[i] for q in Z['mix',w])/len(Z['mix',w])) for i in(0,1)) for w in('mem','order8','proc8','proc24')})
