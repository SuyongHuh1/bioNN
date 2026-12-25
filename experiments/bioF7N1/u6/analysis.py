import csv,math
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list))
for r in csv.DictReader(open('cases.csv')):
    for c,k in(('a','seen'),('b','new')):V['N1 '+r['arm'],r['world'],k,int(r['limit'])][r['seed']].append(100*float(r[c]))
for r in csv.DictReader(open('../../bioF7U6/cases.csv')):
    if r['arm']=='add':
        for c,k in(('seen_whole','seen'),('new_whole','new')):V['U6 add',r['world'],k,int(r['limit'])][r['seed']].append(100*float(r[c]))
P=lambda *k:{s:sum(v)/len(v) for s,v in V[k].items()}
def ci(x):
    x=list(x);n=len(x);a=sum(x)/n;h=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return f'{a:+6.1f} [{a-h:+.1f}, {a+h:+.1f}]'
print('통째로 맞힌 조합 (%), 시드 평균 ±4.5 표준오차. 괄호 뒤는 U6(4096회)와의 시드 짝차')
for w in('xor','both'):
    for k in('seen','new'):
        u=P('U6 add',w,k,4096);print(w,k,'U6 add 4096회',ci(u.values()))
        for a in('split','memo'):
            for l in(64,256,1024):p=P('N1 '+a,w,k,l);print(w,k,f'N1 {a} {l}회',ci(p.values()),'| 차이',ci(p[s]-u[s] for s in u))
