import csv,json
R=list(csv.DictReader(open('cases.csv')));J=json.load(open('arms.json'))
g=lambda a,A,k='right':[float(r[k]) for r in R if r['arm']==a and r['A']==str(A) and r[k]!='']
m=lambda x:sum(x)/max(1,len(x))
def ci(x):n=len(x);q=m(x);return q,4.5*(sum((v-q)**2 for v in x)/(n-1)/n)**.5
print('right / silent / 배운 연결로 더해 맞는 쪽이 큰 시험 / 맞는 쪽÷틀린 쪽. A 2, 4, 6, 8. 끝은 폭주한 시드')
for a in J['arms']:print(f'{a:12s}',' | '.join(f"{m(g(a,A)):3.0f} {m(g(a,A,'silent')):3.0f} {m(g(a,A,'learned_sum')):3.0f} {m(g(a,A,'ratio')):.2f}" for A in J['sizes']),'|',*(int(sum(g(a,A,'dead'))) for A in J['sizes']))
print('decode fixed',*(f"{m(g('fixed',A,'decode')):.0f}" for A in J['sizes']),' two',*(f"{m(g('two',A,'decode')):.0f}" for A in J['sizes']))
print('\n판정, 평균이나 짝차 ±4.5 표준오차')
def T(n,x,op,t):
    q,h=ci(x);lo,hi=q-h,q+h;v=('지지' if lo>t else '기각' if hi<t else '미결') if op=='>' else ('지지' if hi<t else '기각' if lo>t else '미결');print(f'{n:34s}{q:7.2f} [{lo:.2f}, {hi:.2f}] {op} {t} {v}')
d=lambda a,b,A,k='right':[x-y for x,y in zip(g(a,A,k),g(b,A,k))]
T('1 self A8',g('self',8),'<',75);T('1 self-fixed 평균',[sum(t)/3 for t in zip(*(d('self','fixed',A) for A in(2,4,8)))],'<',5)
T('2 fixed A8 decode',g('fixed',8,'decode'),'>',95);T('2 fixed A8 ratio',g('fixed',8,'ratio'),'<',1.3)
T('3 low A8 ratio',g('low',8,'ratio'),'>',1.7);T('3 low A8 learned_sum',g('low',8,'learned_sum'),'>',90)
T('4 low A8',g('low',8),'<',60);T('4 low_self A8',g('low_self',8),'<',60)
for A in(4,6,8):T(f'5 two A{A}',g('two',A),'>',70)
T('5 two-fixed A8',d('two','fixed',8),'>',10);T('5 two-low A8',d('two','low',8),'>',10);T('6 two-two_cut A8',d('two','two_cut',8),'>',10);T('7 two-two_oldrule A8',d('two','two_oldrule',8),'>',10);T('8 two A2',g('two',2),'<',70)
print('\n등록하지 않은 비교');T('two-fixed A6',d('two','fixed',6),'>',0);T('two-fixed A4',d('two','fixed',4),'>',0);T('self A2',g('self',2),'>',75);T('self A4',g('self',4),'>',75)
