import csv,statistics as st,math
arms='edge s1 redraw b1 s2 b2 s4 b4'.split()
seeds=list(range(372000,372024))
D={a:{} for a in arms}
for r in csv.DictReader(open('cases.csv')):
    a=r['arm'];s=int(r['seed'])
    assert s not in D[a] and None not in r and r['dead'] in ('0','1')
    D[a][s]=r
    for k in ('normal','wide'):
        assert len(r[k])==80*(1-int(r['dead'])) and set(r[k])<=set('10ts')
    if a.startswith('b'):assert float(r['palette'])==19
    assert int(r['used'])<=580*(19 if a=='edge' else 1 if a=='redraw' else int(a[-1]))
for a in arms:assert sorted(D[a])==seeds
for s in seeds:assert len({D[a][s]['links'] for a in arms})==1
def col(a,k):
    return [float(D[a][s][k]) for s in seeds]
def freq(a,c='1',k='normal'):
    return [1.25*D[a][s][k].count(c) for s in seeds]
acc={a:freq(a) for a in arms}
def diff(a,b):return [x-y for x,y in zip(acc[a],acc[b])]
def test(name,x,t):
    m=st.mean(x);h=4.5*st.stdev(x)/math.sqrt(len(x))
    p='지지' if m-h>t else '기각' if m+h<t else '미결'
    print(f'- {name} > {t} → {m:.2f} [{m-h:.2f}, {m+h:.2f}] {p}')
    return p=='지지'
print('# Q3T2 집계\n\n|조건|정답 %|표준편차|최저|최고|75 이상 시드|침묵 %|동률 %|폭주 수|넓은 창 %|송신 종류|도착 종류|지연 비트 비율 %|')
print('|---'+'|---:'*12+'|')
for a in arms:
    x=acc[a]
    b=19 if a=='edge' else 1 if a=='redraw' else int(a[-1])
    cost=100 if a=='edge' else st.mean([100*(5*580*b+math.log2(b)*l)/(5*l) for l in col(a,'links')])
    v=[st.mean(x),st.stdev(x),min(x),max(x),sum(z>=75 for z in x),st.mean(freq(a,'s')),st.mean(freq(a,'t')),sum(col(a,'dead')),st.mean(freq(a,k='wide')),st.mean(col(a,'palette')) if a!='edge' else None,st.mean(col(a,'delivered')),cost]
    print('|'+a+'|'+'|'.join('—' if z is None else f'{z:.2f}' for z in v)+'|')
print('\n## 판정\n')
test('edge',acc['edge'],75)
test('절대차 s1, redraw',list(map(abs,diff('s1','redraw'))),10)
for a,b,t in [('b1','s1',10),('s2','s1',10),('s4','s1',10),('b2','s2',5),('b4','s4',5)]:
    test(a+' − '+b,diff(a,b),t)
print('\n## 유지 후보\n')
for a in 's1 b1 s2 b2 s4 b4'.split():
    ok=test(a,acc[a],75)
    noninf=test(a+' − edge',diff(a,'edge'),-10)
    ok=ok and noninf and st.mean(freq(a,'s'))<=10 and not sum(col(a,'dead')) and sum(z>=75 for z in acc[a])>=20
    print('-',a,'통과' if ok else '보류')
print('\nb1/s1 표준편차 비율 %.3f, s1 송신 종류와 정답률의 피어슨 상관 %.3f, 평균 배선 %.1f개.'%(st.stdev(acc['b1'])/st.stdev(acc['s1']),st.correlation(col('s1','palette'),acc['s1']),st.mean(col('edge','links'))))
