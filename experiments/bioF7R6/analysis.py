import csv,json
R=list(csv.DictReader(open('cases.csv')));J=json.load(open('arms.json'))
g=lambda a,k='right':[float(r[k] or 0) for r in R if r['arm']==a]
m=lambda x:sum(x)/len(x)
def ci(x):n=len(x);q=m(x);return q,4.5*(sum((v-q)**2 for v in x)/(n-1)/n)**.5
print('첫째, 둘째: 외우기 %, 남는 세포를 껐을 때 % | 순도, 조합 세포, 덮은 조합')
for a in J['part1']:print(f"{a:12s} {m(g(a)):4.0f} {m(g(a,'free_off')):4.0f} | {m(g(a,'purity')):.2f} {m(g(a,'pair')):5.1f} {m(g(a,'covered')):4.1f}")
print('셋째: xor %, 침묵 %, 갈라진 B 세포 %, 폭주한 시드')
for a in J['part2']:print(f"{a:15s} {m(g(a)):4.0f} {m(g(a,'silent')):4.0f} {m(g(a,'split')):4.0f} {sum(g(a,'dead')):2.0f}")
print('\n판정, 평균이나 짝차 ±4.5 표준오차')
def T(n,x,op,t):
    q,h=ci(x);lo,hi=q-h,q+h;v=('지지' if lo>t else '기각' if hi<t else '미결') if op=='>' else ('지지' if hi<t else '기각' if lo>t else '미결');print(f'{n:36s}{q:7.2f} [{lo:.2f}, {hi:.2f}] {op} {t} {v}')
d=lambda a,b,k='right':[x-y for x,y in zip(g(a,k),g(b,k))]
T('1 pair3-none',d('pair3','none'),'>',10);T('2 pair3-impure_.1',d('pair3','impure_.1'),'>',15);T('2 impure_.1-none',d('impure_.1','none'),'<',5)
T('3 pair3-impure_.03',d('pair3','impure_.03'),'>',5);T('4 pair3-jitter',d('pair3','jitter'),'<',10);T('5 순도 self_inh-self',d('self_inh','self','purity'),'<',.1)
T('6 A4 네 배-한 배',d('q2_A4_x4','q2_A4_x1'),'>',5);T('6 A4 네 배',g('q2_A4_x4'),'>',80);T('7 q2_A8_x4',g('q2_A8_x4'),'<',75)
T('8 cap_A8_x4',g('cap_A8_x4'),'>',60);T('8 A->B를 끊은 차이',d('cap_A8_x4','cap_A8_x4_cut'),'>',10);T('9 cap_A8 네 배-한 배',d('cap_A8_x4','cap_A8_x1'),'>',0);T('10 cap_A4_x4',g('cap_A4_x4'),'>',70)
print('\n등록하지 않은 비교');T('pair3-few_.4',d('pair3','few_.4'),'>',0);T('pair3-late',d('pair3','late'),'>',0);T('impure_.03-none',d('impure_.03','none'),'>',0);T('외우기 self_inh-self',d('self_inh','self'),'>',0);T('cap-q2 A8 x4',d('cap_A8_x4','q2_A8_x4'),'>',0);T('A8 q2 네 배-한 배',d('q2_A8_x4','q2_A8_x1'),'>',0)
