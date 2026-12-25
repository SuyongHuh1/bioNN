import csv,math,os,sys
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list));Z=defaultdict(list)
def load(p):
    for r in csv.DictReader(open(p)):
        if r['limit']!='256' or r['part'] in('up','low','block2','block3'):continue
        w=r['world']+(r['part'] if r['part'][0] in 'bs' else '')
        for c in'ab':V[r['circuit'],w,c][r['seed']].append(100*float(r[c]))
        if r['part']!='speak':Z[r['circuit'],r['world']].append((int(r['cells']),int(r['links'])))
P=lambda c,w,k='a':{s:sum(v)/len(v) for s,v in V[c,w,k].items()}
def ci(x):
    x=list(x);n=len(x);a=sum(x)/n;s=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-s,a+s
f=lambda c:'%.1f [%.1f, %.1f]'%c
D=lambda a,b,w,k='a':[P(a,w,k)[s]-P(b,w,k)[s] for s in P(a,w,k)]
def judge(n,t,x,z,up=1):
    c=ci(x);r='지지' if (c[1]>z if up else c[2]<z) else '기각' if (c[2]<z if up else c[1]>z) else '미결';print(f'{n} {t} {">" if up else "<"} {z}: {f(c)} {r}')
def table(cs,ws):
    for k,t in(('a','겪은 것 (proc은 다음 한 장면)'),('b','처음 보는 조합 (proc은 혼자 끝까지)')):
        print('\n'+t)
        for w in ws:
            if k=='b' and w in('mem','seqblock1','seqblock4'):continue
            print(f'{w:10s}','  '.join(f'{c} {f(ci(P(c,w,k).values()))}' for c in cs if P(c,w,k)))
WS=['mem','seqblock1','seqblock4','xor','both','proc8','proc24','order4','order8','recent6','vary6','wait26']
if __name__=='__main__':
    load('cases.csv');print('256회, 시드 여덟 평균 [±4.5 표준오차] %');table(['N1','N2','time','no_wait','no_gate','narrow','blind'],WS);print('\n판정')
    judge(1,'외우기 time-N2',D('time','N2','mem'),10);judge(2,'첫 묶음 time-N2',D('time','N2','seqblock1'),15);judge(2,'마지막 묶음 time-N2',D('time','N2','seqblock4'),25)
    judge(3,'8장면 과정 혼자 time-N2',D('time','N2','proc8','b'),10);judge(4,'order4 time-N2',D('time','N2','order4'),10);judge(5,'wait26 time-N2',D('time','N2','wait26'),15)
    for w in('xor','both'):judge(6,w+' time-N2',D('time','N2',w),-5)
    for c in('no_wait','no_gate','narrow'):judge(7,f'order4 {c}-time',D(c,'time','order4'),0,0)
    judge(8,'긴 과정 24개 time-N2',D('time','N2','proc24'),0,0);judge(9,'order4 time-N1',D('time','N1','order4'),0,0);judge(10,'외우기 time-N1',D('time','N1','mem'),0)
    print('보조');[print(w,'blind-time',f(ci(D('blind','time',w)))) for w in('mem','seqblock1','order4','wait26')];[print(w,c+'-time',f(ci(D(c,'time',w)))) for w in('mem','seqblock1','wait26') for c in('no_wait','no_gate','narrow')];[print(w,'time-N1',f(ci(D('time','N1',w)))) for w in WS]
