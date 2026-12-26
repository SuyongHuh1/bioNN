import csv,json
R=list(csv.DictReader(open('cases.csv')));J=json.load(open('arms.json'))
def g(w,a,A=0,t='right',k='right'):return [float(r[k]) for r in R if (r['world'],r['arm'],int(r['A']),r['task'])==(w,a,A,t) and r[k]!='']
m=lambda x:sum(x)/max(1,len(x))
def ci(x):n=len(x);q=m(x);return q,4.5*(sum((v-q)**2 for v in x)/(n-1)/n)**.5
print('xor: 맞힌 % / 침묵 % / 먼저 켜진 쪽으로 읽음 % / B 묶음의 크기 / 맞는 쪽÷틀린 쪽 / 폭주')
for a,(b,x,S) in J['arms'].items():
    for A in S:print(f"{a:11s} A{A:<3d}{m(g('xor',a,A)):4.0f} {m(g('xor',a,A,k='silent')):4.0f} {m(g('xor',a,A,k='race')):4.0f} {m(g('xor',a,A,k='packet')):5.1f} {m(g('xor',a,A,k='ratio')):5.2f} {sum(g('xor',a,A,k='dead')):3.0f}")
print('\n값 바꾸기: A 4, A 8 (폭주)');n=0
for k in J['vary']:
    for f in J['factors']:
        a=f'{k}x{f}';x,y=m(g('vary',a,4)),m(g('vary',a,8));n+=x>70 and y>70;print(f"{a:8s}{x:4.0f} {y:4.0f} ({sum(g('vary',a,4,k='dead'))+sum(g('vary',a,8,k='dead')):.0f})")
print('\n다른 과제: 맞힌 % (침묵 %)')
T9=[('mem32','seen'),('xor32','seen'),('xor32','new'),('seq32','after1.b1'),('seq32','all.b1'),('seq32','all.b4'),('time','order'),('time','gap'),('time','length')]+[('chain',f'step{i}') for i in range(1,7)]
for w,t in T9:print(f'{w} {t:10s}',' '.join(f"{a} {m(g(w,a,0,t)):.0f} ({m(g(w,a,0,t,'silent')):.0f})" for a in('pass','fixed')))
print('폭주',{f'{w} {a}':int(sum(g(w,a,0,t,'dead'))) for w,t in(('mem32','seen'),('xor32','seen'),('seq32','all.b1'),('time','order'),('chain','step1')) for a in('pass','fixed')})
print('\n판정, 평균이나 짝차 ±4.5 표준오차')
def T(n,x,op,t):
    q,h=ci(x);lo,hi=q-h,q+h;v=('지지' if lo>t else '기각' if hi<t else '미결') if op=='>' else ('지지' if hi<t else '기각' if lo>t else '미결');print(f'{n:34s}{q:7.2f} [{lo:.2f}, {hi:.2f}] {op} {t} {v}')
p=lambda A:g('xor','pass',A);d=lambda x,y:[a-b for a,b in zip(x,y,strict=True)]
for A in(2,4,6,8):T(f'1 pass A{A}',p(A),'>',75)
for A,t in((3,75),(5,75),(12,65)):T(f'2 pass A{A}',p(A),'>',t)
z=[a/b for a,b in zip(g('xor','pass',8,k='packet'),g('xor','pass',2,k='packet'))];T('3 묶음 A8/A2',z,'>',.7);T('3 묶음 A8/A2',z,'<',1.3)
for n9,a,t in(('4','strong',15),('5','same_delay',10),('6','no_expect',20),('6','cut',25),('7','target',10)):T(f'{n9} pass-{a}',d(p(8),g('xor',a,8)),'>',t)
T('8 slow_inh-pass',d(g('xor','slow_inh',8),p(8)),'<',5);print('9 두 크기 모두 70을 넘는 변형',n,'/ 20','지지' if n>=14 else '기각')
q=g('mem32','pass',0,'seen');T('10 외우기',q,'>',50);T('10 외우기 pass-fixed',d(q,g('mem32','fixed',0,'seen')),'>',10)
T('11 처음 보는 xor',g('xor32','pass',0,'new'),'<',20);T('11 잇기 4~6째',[sum(t)/3 for t in zip(*(g('chain','pass',0,f'step{i}') for i in(4,5,6)))],'<',20);T('11 첫 묶음',g('seq32','pass',0,'all.b1'),'<',50)
T('12 순서',g('time','pass',0,'order'),'>',75);T('12 간격',g('time','pass',0,'gap'),'>',75)
print('\n등록하지 않은 비교');T('pass-no_tired A8',d(p(8),g('xor','no_tired',8)),'>',0);T('겪은 xor32',g('xor32','pass',0,'seen'),'>',50);T('첫 묶음 pass-fixed',d(g('seq32','pass',0,'all.b1'),g('seq32','fixed',0,'all.b1')),'>',0)
