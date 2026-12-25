import csv,json
from collections import defaultdict
V=defaultdict(dict);X=defaultdict(set);L=defaultdict(dict)
for r in csv.DictReader(open('cases.csv')):
    k=(r['arm'],r['world'],r['task']);V[k][r['seed']]=100*float(r['right'])
    if r['dead']=='1':X[r['arm'],r['world']].add(r['seed'])
    if r['links']:L[r['arm'],r['world']][r['seed']]=float(r['links'])
J=json.load(open('arms.json'));S=[str(s) for s in range(J['seeds'][0],J['seeds'][1]+1)]
def g(a,w,t):
    if t=='chain':return [sum(V[a,w,f'step{k}'][s] for k in(4,5,6))/3 for s in S]
    return [V[a,w,t][s] for s in S]
m=lambda x:sum(x)/len(x)
def ci(x):n=len(x);q=m(x);return q,4.5*(sum((v-q)**2 for v in x)/(n-1)/n)**.5
print('fork / free / steps (폭주한 시드 수). FK',J['forks'])
for a in J['main']:print(f'{a:10s}',' | '.join(f"{m(g(a,f'fork{k}','fork')):3.0f}/{m(g(a,f'fork{k}','free')):3.0f}/{m(g(a,f'fork{k}','steps')):3.0f} ({len(X[a,f'fork{k}'])})" for k in J['forks']),'links FK4',round(m([L[a,'fork4'][s] for s in S])))
for a in J['vary']:print(f'{a:10s}',f"{m(g(a,'fork4','fork')):3.0f}/{m(g(a,'fork4','free')):3.0f}/{m(g(a,'fork4','steps')):3.0f} ({len(X[a,'fork4'])})")
for a in J['old']:print(f'{a:10s}',' '.join(f"{t} {m(g(a,'old1',t)):.0f}" for t in('order','gap','length')),f"chain {m(g(a,'old2','chain')):.0f} 폭주",len(X[a,'old1']),len(X[a,'old2']))
print('\n판정, 평균이나 짝차 ±4.5 표준오차')
def T(n,x,op,t):
    q,h=ci(x);lo,hi=q-h,q+h;v=('지지' if lo>t else '기각' if hi<t else '미결') if op=='>' else ('지지' if hi<t else '기각' if lo>t else '미결');print(f'{n:34s}{q:6.1f} [{lo:.1f}, {hi:.1f}] {op} {t} {v}')
d=lambda a,b,w,t:[x-y for x,y in zip(g(a,w,t),g(b,w,t))]
for a in('r3','r4'):
    for k in(3,4):T(f'1 {a} FK{k} fork',g(a,f'fork{k}','fork'),'<',65)
T('2 full FK3 fork',g('full','fork3','fork'),'>',75);T('2 full FK4 fork',g('full','fork4','fork'),'>',65)
T('3 full-no_linger',d('full','no_linger','fork4','fork'),'>',10);T('4 full-wipe',d('full','wipe','fork4','fork'),'>',10);T('5 full-no_expect',d('full','no_expect','fork4','fork'),'>',10)
T('6 free FK3 full-r3',d('full','r3','fork3','free'),'>',10);T('7 full FK6 fork',g('full','fork6','fork'),'<',80)
print('8 fork 65를 넘는 변형',sum(m(g(a,'fork4','fork'))>65 for a in J['vary']),'/ 10, 폭주 HS_.4',len(X['HS_.4','fork4']),'HG_2.7',len(X['HG_2.7','fork4']))
T('9 order',g('full','old1','order'),'>',80);T('9 gap',g('full','old1','gap'),'>',90);T('9 chain full-r3',d('full','r3','old2','chain'),'>',0)
print('\n등록하지 않은 비교')
for k in(4,6):
    for t in('free','steps'):T(f'{t} FK{k} full-r3',d('full','r3',f'fork{k}',t),'>',0)
T('length full-r3',d('full','r3','old1','length'),'>',0);T('chain full-r4',d('full','r4','old2','chain'),'>',0)
T('fork FK6 full',g('full','fork6','fork'),'>',50);T('order full-r3',d('full','r3','old1','order'),'>',0)
T('links FK4 full/r3',[L['full','fork4'][s]/L['r3','fork4'][s] for s in S],'<',1)
