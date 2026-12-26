import csv,statistics as st,math
from collections import defaultdict
data=defaultdict(dict)
seeds=range(371000,371012)
arms=['edge','send','recv','pre','all','A','B','AB','other','local','restore','plastic']+['f'+str(i) for i in range(1,20)]
for r in csv.DictReader(open('cases.csv')):
    s=int(r['seed']);a=r['arm']
    assert s in seeds and a in arms and s not in data[a] and None not in r
    assert r['dead'] in ('0','1')
    dead=int(r['dead'])
    for k in ('normal','wide'):
        assert len(r[k])==80*(1-dead) and set(r[k])<=set('10ts')
    if not dead:
        assert 0<=float(r['test'])<=1 and 0<=int(r['active'])<=96
        for k in ('own','wrong'):assert 0<=int(r[k])<=8*int(r['active'])
    data[a][s]=r
for a in arms:assert sorted(data[a])==list(seeds),a
for s in seeds:
    for k in data['edge'][s]:
        if k!='arm':assert data['edge'][s][k]==data['restore'][s][k]
    assert data['edge'][s]['dead']=='0'
    assert len({data[a][s]['train'] for a in ['edge','all','A','B','AB','local','other','plastic']})==1
def score(a,s,w='normal'):
    if a=='best':return max(score('f'+str(i),s,w) for i in range(1,20))
    return data[a][s][w].count('1')*1.25
def mean(a,w='normal'):return st.mean(score(a,s,w) for s in seeds)
def obs(a,fn):
    xs=[fn(r) for r in data[a].values() if r['dead']=='0']
    return st.mean(xs) if xs else None
def silent(a):return obs(a,lambda r:r['normal'].count('s')*1.25)
def rate(a):return obs(a,lambda r:1000*float(r['test']))
def dead(a):return sum(int(r['dead']) for r in data[a].values())
print('# Q3T 결과표\n\n|조건|정답 %|넓은 창 %|침묵 %|발화 동률 %|훈련 ‰|시험 ‰|활성 수|자기|다른 답|폭주 수|')
print('|---'+'|---:'*10+'|')
for a in arms:
    vals=[mean(a),mean(a,'wide'),silent(a),obs(a,lambda r:r['normal'].count('t')*1.25),obs(a,lambda r:float(r['train'])*1000),rate(a),obs(a,lambda r:int(r['active']))]
    vals.extend(obs(a,lambda r:int(r[k])/max(1,int(r['active']))) for k in ('own','wrong'))
    print('|'+a+'|'+'|'.join('—' if x is None else f'{x:.2f}' for x in vals)+f'|{dead(a)}|')
print('\n## 판정\n')
def test(a,b,limit,w='normal'):
    v=[score(a,s,w)-(score(b,s,w) if b else 0) for s in seeds]
    m=st.mean(v);h=4.5*st.stdev(v)/math.sqrt(12)
    ans='지지' if m-h>limit else '기각' if m+h<limit else '미결'
    note=''
    if b and b!='best':
        if dead(a)+dead(b) or abs(silent(a)-silent(b))>10 or not .8<=rate(b)/rate(a)<=1.2:note=' (선택성 해석 유보)'
    print('- '+('넓은 창 ' if w=='wide' else '')+a+(' − '+b if b else '')+f' > {limit} → {m:.2f} [{m-h:.2f}, {m+h:.2f}] {ans}'+note)
test('edge',None,75)
for b in ('best','send','recv'):test('edge',b,10)
test('edge','all',20);test('pre','all',20);test('pre',None,75)
for b in ('A','B','local'):test('edge',b,10)
test('other','AB',15);test('edge','all',15,'wide')
print('\n시드마다 고정 지연 최고값을 따로 고른 평균 %.2f%%. 복구 12시드 일치.'%mean('best'))
