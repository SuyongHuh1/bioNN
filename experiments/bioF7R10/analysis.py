import csv,json
J=json.load(open('arms.json'));D={}
for r in csv.DictReader(open('cases.csv')):D.setdefault((r['world'],r['arm'],int(r['A'])),{}).setdefault(int(r['seed']),{})[r['task']]=(float(r['right']),float(r['silent']),int(r['dead']))
def g(w,a,A=0,ts=None,i=0):
    o=[]
    for s,d in sorted(D[w,a,A].items()):
        if 'dead' in d:o.append(d['dead'][i]);continue
        q=[d[t][i] for t in(ts or list(d))];o.append(sum(q)/len(q))
    return o
m=lambda x:sum(x)/len(x);S=['step4','step5','step6'];x8=lambda a:g('xor',a,8);ch=lambda a:g('chain',a,0,S)
dead=lambda w,a,A=0:sum('dead' in d for d in D[w,a,A].values())
print('가르기: 맞힌 % / 침묵 % / 폭주')
for A in J['sizes']:print(f"A{A:<3d}{m(g('xor','new',A)):5.1f} {m(g('xor','new',A,None,1)):5.1f} {dead('xor','new',A)}")
print('\nA 여덟 / 잇기 1~6째 / 폭주(가르기, 잇기)')
for a in['new']+list(J['arms']):print(f'{a:13s}{m(x8(a)):5.1f} |',' '.join(f"{m(g('chain',a,0,[f'step{i}'])):4.0f}" for i in range(1,7)),'|',dead('xor',a,8),dead('chain',a))
print('\n값 바꾸기: A 여덟 / 잇기 4~6째 / 폭주');n=0
for k in J['vary']:
    for f in J['factors']:a=f'{k}x{f}';p,q=m(x8(a)),m(ch(a));ok=p>70 and q>60;n+=ok;print(f"{a:8s}{p:5.0f} {q:5.0f} {dead('xor',a,8)} {dead('chain',a)} {'O' if ok else '-'}")
print('\n다른 과제: 맞힌 % (침묵 %)  new | r9')
for w,ts in(('mem32',['seen']),('xor32',['seen','new']),('seq32',['after1.b1','all.b1','all.b2','all.b3','all.b4']),('time',['order','gap','length'])):
    for t in ts:print(f'{w} {t:10s}',' | '.join(f"{m(g(w,a,0,[t])):.0f} ({m(g(w,a,0,[t],1)):.0f})" for a in('new','r9')))
    print(w,'폭주',dead(w,'new'),dead(w,'r9'))
print('\n판정, 평균이나 짝차 ±4.5 표준오차')
def T(n,x,op,t):
    N=len(x);q=m(x);h=4.5*(sum((v-q)**2 for v in x)/(N-1)/N)**.5;lo,hi=q-h,q+h;v=('지지' if lo>t else '기각' if hi<t else '미결') if op=='>' else ('지지' if hi<t else '기각' if lo>t else '미결');print(f'{n:28s}{q:7.1f} [{lo:.1f}, {hi:.1f}] {op} {t} {v}')
d=lambda x,y:[a-b for a,b in zip(x,y,strict=True)]
T('1 A8',x8('new'),'>',80);T('1 잇기 4~6째',ch('new'),'>',70)
for A,t in((2,80),(3,80),(4,80),(5,80),(6,80),(12,70),(16,60)):T(f'2 A{A}',g('xor','new',A),'>',t)
T('3 잇기 new-r9',d(ch('new'),ch('r9')),'>',50);T('3 A8 new-r9',d(x8('new'),x8('r9')),'>',-5)
for a,t in(('fast_learn',20),('short_delay',40),('strong_start',40)):T(f'4 잇기 new-{a}',d(ch('new'),ch(a)),'>',t)
for a,t in(('same_delay',20),('no_expect',20),('strong_stim',15),('cut',20)):T(f'5 A8 new-{a}',d(x8('new'),x8(a)),'>',t)
for w,t,q in(('mem32','seen',60),('xor32','seen',70),('time','order',85),('time','gap',80)):T(f'6 {w} {t}',g(w,'new',0,[t]),'>',q)
T('7 처음 보는 xor',g('xor32','new',0,['new']),'<',20);T('7 첫 묶음',g('seq32','new',0,['all.b1']),'<',50)
print('8 둘 다 넘는 변형',n,'/ 24','지지' if n>=12 else '기각')
print('\n등록하지 않은 비교')
for a in J['arms']:T(f'A8 new-{a}',d(x8('new'),x8(a)),'>',0);T(f'잇기 new-{a}',d(ch('new'),ch(a)),'>',0)
for w,t in(('mem32','seen'),('seq32','all.b1'),('time','length')):T(f'{w} {t} new-r9',d(g(w,'new',0,[t]),g(w,'r9',0,[t])),'>',0)
