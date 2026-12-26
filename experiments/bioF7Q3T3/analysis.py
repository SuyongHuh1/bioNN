import csv,statistics as st,math
arms='edge s1 b1 cycle cycle37 cycleRnd near near37 nearRnd distance leak'.split()
seeds=list(range(373000,373024))
D={a:{} for a in arms}
for r in csv.DictReader(open('cases.csv')):
    a=r['arm'];s=int(r['seed'])
    assert s not in D[a] and None not in r and r['dead'] in ('0','1')
    D[a][s]=r
    for k in ('normal','wide'):
        assert len(r[k])==80*(1-int(r['dead'])) and set(r[k])<=set('10ts')
    if a not in ('edge','distance'):assert int(r['used'])==580
for a in arms:assert sorted(D[a])==seeds,a
for s in seeds:
    assert len({D[a][s]['links'] for a in arms})==1
    assert D['near'][s]['before']==D['s1'][s]['before']
    for col in ['before','after','exchanges']:
        assert len({D[a][s][col] for a in ('near','near37','nearRnd')})==1
def vals(a,k):
    return [float(D[a][s][k]) for s in seeds if D[a][s][k]!='']
def freq(a,c='1',k='normal'):
    return [1.25*D[a][s][k].count(c) for s in seeds]
acc={a:freq(a) for a in arms}
def diff(a,b):return [x-y for x,y in zip(acc[a],acc[b])]
def test(name,x,t):
    m=st.mean(x);h=4.5*st.stdev(x)/math.sqrt(len(x))
    p='지지' if m-h>t else '기각' if m+h<t else '미결'
    print(f'- {name} > {t} → {m:.2f} [{m-h:.2f}, {m+h:.2f}] {p}')
    return p=='지지'
print('# Q3T3 집계\n\n|조건|정답 %|표준편차|최저|75 이상 시드|침묵 %|동률 %|폭주 수|넓은 창 %|송신 종류|도착 종류|훈련 ‰|시험 ‰|')
print('|---'+'|---:'*12+'|')
for a in arms:
    x=acc[a]
    v=[st.mean(x),st.stdev(x),min(x),sum(z>=75 for z in x),st.mean(freq(a,'s')),st.mean(freq(a,'t')),sum(vals(a,'dead')),st.mean(freq(a,k='wide')),st.mean(vals(a,'palette')) if a not in ('edge','distance') else None,st.mean(vals(a,'delivered'))]
    for k in ['train','test']:
        z=[float(r[k])*1000 for r in D[a].values() if r['dead']=='0']
        v.append(st.mean(z) if z else None)
    print('|'+a+'|'+'|'.join('—' if z is None else f'{z:.2f}' for z in v)+'|')
print('\n## 판정\n')
for a in ('edge','b1'):test(a,acc[a],75)
for a in ('cycle','near'):
    for b,t in [(a+'Rnd',10),('s1',10),('b1',-10)]:
        test(a+' − '+b,diff(a,b),t)
test('near 중복 쌍 감소율 (%)',[100*(1-y/x) for x,y in zip(vals('near','before'),vals('near','after'))],50)
print('\n평균 중복 쌍 %.2f → %.2f, 평균 교환 %.2f회.'%tuple(st.mean(vals('near',k)) for k in ('before','after','exchanges')))
print('\n## 유지 후보\n')
for a in arms[3:]:
    ok=test(a,acc[a],75)
    noninf=test(a+' − edge',diff(a,'edge'),-10)
    ok=ok and noninf and st.mean(freq(a,'s'))<=10 and not sum(vals(a,'dead')) and sum(z>=75 for z in acc[a])>=20
    print('-',a,'통과' if ok else '보류')
