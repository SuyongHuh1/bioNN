import csv,statistics as st,collections,math
d=collections.defaultdict(dict)
for r in csv.DictReader(open('more.csv')):
    a=r['task']+'.'+r['probe']
    s=r['seed']
    assert s not in d[a] and None not in r
    assert set(r['fwd']+r['rev'])<=set('10ts')
    assert len(r['fwd'])==80*(1-int(r['dead']))
    assert len(r['rev'])==(0 if a.startswith('F') else len(r['fwd']))
    d[a][s]=r
assert len(d)==10
seeds=[str(i) for i in range(375100,375116)]
for s in seeds:assert len({q[s]['table'] for q in d.values()})==1
def freq(a,s,c):
    r=d[a][s];x=r['fwd']+r['rev']
    return 100*x.count(c)/max(1,len(x))
print('# 추가 실험\n\n|조건|정답 %|침묵 %|발화 동률 %|오답 %|폭주|입력 문턱 보정|결과 문턱 보정|')
print('|---|---:|---:|---:|---:|---:|---:|---:|')
for a,q in d.items():
    assert sorted(q)==seeds
    v=[st.mean(freq(a,s,k) for s in seeds) for k in '1st0']
    v.append(sum(int(r['dead']) for r in q.values()))
    v.extend(st.mean(float(r[k]) for r in q.values()) for k in ['input','output'])
    print('|'+a+'|'+'|'.join('%.3f'%z for z in v)+'|')
print('\n문턱 보정은 개입 전 훈련 종료 상태의 평균이다.\n')
def test(a,b,t):
    v=[freq(a,s,'1')-(freq(b,s,'1') if b else 0) for s in seeds]
    x=st.mean(v);h=4.5*st.stdev(v)/4
    print('- '+a+(' − '+b if b else '')+f' > {t} → {x:.2f} [{x-h:.2f}, {x+h:.2f}] '+('지지' if x-h>t else '기각' if x+h<t else '미결'))
for a,b,t in [('F240','F120',-10),('F120','O60',50),('F240','O120',50),('S120','O120',25),('S120','',75)]:
    test(a+'.base',b+'.base' if b else '',t)
test('O120.gain','O120.base',10)
for k,t in [('zero',25),('perm',10),('avg',10)]:test('F120.quiet','F120.'+k,t)
