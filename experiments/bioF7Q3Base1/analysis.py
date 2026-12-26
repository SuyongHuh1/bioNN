import csv,statistics as st,math,collections
from measure import jobs
d=collections.defaultdict(dict)
for r in csv.DictReader(open('cases.csv')):
    a=r['task']+'.'+r['probe']
    s=r['seed']
    assert s not in d[a] and None not in r
    assert set(r['bits']+r['path'])<=set('10ts')
    assert len(r['bits'])==(10 if a=='chain.base' else 80)*(1-int(r['dead']))
    if a=='chain.base':assert len(r['path'])==4*len(r['bits']) and r['path'][::4]==r['bits']
    d[a][s]=r
assert len(d)==16
for s,t,y in jobs():
    for a,q in d.items():
        if a.split('.')[0]==t:assert q[s]['table']==y
def rows(a):return [d[a][str(s)] for s in range(375000,375016)]
def freq(a,x='1'):
    return [100*r['bits'].count(x)/(10 if a=='chain.base' else 80) for r in rows(a)]
m=st.mean
acc={a:freq(a) for a in d}
print('# 결과\n\n|학습.시험|정답 %|침묵 %|발화 동률 %|오답 %|폭주 수|')
print('|---|---:|---:|---:|---:|---:|')
for a in d:
    print('|'+a+'|'+'|'.join('%.2f'%m(freq(a,k)) for k in '1st0')+'|'+str(sum(int(r['dead']) for r in rows(a)))+'|')
print('\n## 사전 판정\n')
def test(label,x,b):
    v=m(x);h=4.5*st.stdev(x)/math.sqrt(len(x)) if len(x)>1 else 1000
    ans='미결' if len(x)<8 else '지지' if v-h>b else '기각' if v+h<b else '미결'
    print(f'- {label} > {b} → {v:.2f} [{v-h:.2f}, {v+h:.2f}] {ans}')
def cmp(a,b,t,k='1'):
    test(a+' − '+b+(' 침묵' if k=='s' else ''),[x-y for x,y in zip(freq(a,k),freq(b,k))],t)
test('core.base',acc['core.base'],75)
cmp('one.base','core.base',3,'s')
sil=[r for r in rows('one.base') if 's' in r['bits']]
test('문턱 10% 안의 침묵 비율', [100*int(r['close'])/r['bits'].count('s') for r in sil],50)
for a in ['one.half','one.gain']:
    cmp('one.base',a,3,'s');cmp(a,'one.base',3)
for a in ['core.quiet','core.weights']:cmp(a,'core.base',-10)
cmp('core.quiet','core.adapt',25)
for a in ['reverse.base','joint.forward','joint.reverse']:test(a,acc[a],75)
cmp('joint.forward','core.base',-10);cmp('joint.reverse','reverse.base',-10)
test('첫 전이',acc['chain.base'],75)
paths=[[r['path'][i:i+4] for i in range(0,40,4)] for r in rows('chain.base')]
test('네 전이 모두 정답',[10*p.count('1111') for p in paths],50)
print('\n## 보조 진단\n')
print('- 과정의 1~4번째 전이 정답률 %',*[sum(p[j:j+1]=='1' for row in paths for p in row)*100/160 for j in range(4)])
print('- 같은 조합 양방향 동시 정답률 %',100*sum(x==y=='1' for a,b in zip(rows('joint.forward'),rows('joint.reverse')) for x,y in zip(a['bits'],b['bits']))/1280)
print('- 침묵 관측 시드',len(sil),'침묵 수',sum(r['bits'].count('s') for r in sil),'근접',sum(int(r['close']) for r in sil))
for k in ('gap','exc','fast','both'):print('-',k,'침묵별 평균',round(sum(float(r[k]) for r in sil)/sum(r['bits'].count('s') for r in sil),5))
for a in ['one.half','one.gain']:
    c=collections.Counter(x+y for r,q in zip(rows('one.base'),rows(a)) for x,y in zip(r['bits'],q['bits']))
    print('-',a,'기존 침묵에서 정답·침묵·동률·오답 수',*[c['s'+k] for k in '1st0'],'기존 정답에서 실패 수',sum(c['1'+k] for k in 'st0'))
