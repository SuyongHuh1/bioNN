import csv,statistics as st,math
from collections import defaultdict
D=defaultdict(dict)
seeds=range(374000,374024)
for r in csv.DictReader(open('cases.csv')):
    s=int(r['seed']);a=r['arm']
    assert s not in D[a] and None not in r and r['dead'] in ('0','1')
    for k in ('normal','wide'):
        assert len(r[k])==80*(1-int(r['dead'])) and set(r[k])<=set('10ts')
    D[a][s]=r
assert len(D)==16 and all(sorted(q)==list(seeds) for q in D.values())
def freq(a,symbol='1',k='normal'):
    return [1.25*D[a][s][k].count(symbol) for s in seeds]
A={a:freq(a) for a in D}
def sub(x,y):return [i-j for i,j in zip(x,y)]
def test(a,b='',t=75):
    vals=A[a] if not b else sub(A[a],A[b])
    m=st.mean(vals);e=4.5*st.stdev(vals)/math.sqrt(len(vals))
    ans='지지' if m-e>t else '기각' if m+e<t else '미결'
    print('- '+a+(' − '+b if b else '')+f' > {t} → {m:.2f} [{m-e:.2f}, {m+e:.2f}] {ans}')
    return ans=='지지'
print('# Q3T4 결과\n\n|조건|정답 %|표준편차|최저|75 이상 시드|침묵 %|동률 %|폭주 수|넓은 창 %|송신 종류|도착 종류|')
print('|---'+'|---:'*10+'|')
for a,x in A.items():
    v=[st.mean(x),st.stdev(x),min(x),sum(i>=75 for i in x),st.mean(freq(a,'s')),st.mean(freq(a,'t')),sum(int(r['dead']) for r in D[a].values()),st.mean(freq(a,k='wide'))]
    v+=[st.mean(float(r[k]) for r in D[a].values()) for k in ['palette','delivered']]
    print('|'+a+'|'+'|'.join('—' if z==-1 else f'{z:.2f}' for z in v)+'|')
print('\n## 사전 판정\n')
test('c37P')
keep=[test('c37X'),test('c37X','c37P',-10),test('c37X','edgeX',-10)]
A['간격 이득의 감소 P→X']=sub(sub(A['c37P'],A['c1P']),sub(A['c37X'],A['c1X']))
test('간격 이득의 감소 P→X',t=10)
test('mix1X','c1X',-10)
for a in ['mix37X','off7X','off113X']:
    keep.extend([test(a,'c37X',-10),test(a)])
for a in ['c7X','c19X','c73X']:
    ok=[test(a),test(a,'edgeX',-10)]
    print('-',a,'대체 후보' if all(ok) else '보류')
test('c37R');test('c37R','edgeR',-10);test('c37X','c37R',10)
print('\n재분류 유지',all(keep[:3]),'· 지정한 37 배치 전반 유지',all(keep))
