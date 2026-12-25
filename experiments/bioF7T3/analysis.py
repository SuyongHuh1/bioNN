import sys;sys.path.insert(0,'../bioF7E4')
from analysis import *
load('../bioF7E4/cases.csv');load(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')
print('256회, 시드 여덟 평균 [±4.5 표준오차] %. N1, N2, time은 F7-E4의 값(같은 시드)');table(['N1','N2','time','give','no_far','no_fade'],WS)
print('기다림을 뺌',{w:f(ci(P('nw_give',w).values())) for w in ('mem','order4','wait26','proc8') if P('nw_give',w)})
print('\n판정');T=[('mem','a','외우기'),('seqblock1','a','첫 묶음'),('proc8','b','8장면 과정 혼자'),('order4','a','order4'),('wait26','a','wait26')]
for w,k,n in T:judge(1,n+' give-time',D('give','time',w,k),-10)
for w,k,n in T:judge(2,n+' give-N2',D('give','N2',w,k),10)
judge(3,'order4 no_far-give',D('no_far','give','order4'),0,0);judge(4,'8장면 과정 혼자 no_fade-give',D('no_fade','give','proc8','b'),-20,0);judge(5,'외우기 no_wait-give',D('nw_give','give','mem'),-10,0)
judge(6,'외우기 켜진 이웃의 비율',P('give','memspeak').values(),40,0);judge(6,'그 가운데 최근 자극을 듣는 몫',P('give','memspeak','b').values(),75,0)
print('보조')
for w,k in(('order4','a'),('wait26','a'),('proc8','b'),('mem','a')):
    for c in('no_far','no_fade','nw_give'):print(w,k,c+'-give',f(ci(D(c,'give',w,k))))
for w in WS:print(w,'give-time',f(ci(D('give','time',w))),'give-N1',f(ci(D('give','N1',w))))
for w in('mem','order4','proc8'):
    for c in('no_far','give'):print(w,c,'켜진 이웃',f(ci(P(c,w+'speak').values())),'최근을 듣는 몫',f(ci(P(c,w+'speak','b').values())))
