import csv,itertools,statistics as st
from collections import Counter
from collect import jobs
raw=list(csv.DictReader(open('raw.csv')))
groups={k:list(g) for k,g in itertools.groupby(raw,lambda x:tuple(x[k] for k in ('seed','table','gap','arm')))}
assert list(groups)==jobs
cases=[]
for (seed,table,gap,arm),block in groups.items():
    assert not any(x['r']=='burst' for x in block),'폭주 발생, 기전 보류'
    assert [tuple(int(x[k]) for k in 'rbad') for x in block]==[(r,b,a,d) for r in range(5) for b,a,d in itertools.product(range(4),repeat=3) if a!=d]
    z=dict(seed=seed,table=table,arm=arm,match=100*st.mean(x['N']==x['R'] for x in block),
           err=max(float(x['err']) for x in block),
           mass=100*sum(float(x['common']) for x in block)/sum(float(x['total']) for x in block),
           both=st.mean(int(x['both']) for x in block),one=st.mean(int(x['one']) for x in block))
    split=[[],[]]
    for x in block:
        y=lambda k:table[int(x[k])*4+int(x['b'])]
        split[int(y('a')!=y('d'))].append(x)
    assert list(map(len,split))==[80,160]
    for name,part in [('R',block[::3])]+[(f+m,p) for f in 'TPJEF' for m,p in zip('so',split)]:
        c=Counter(x[name[0]] for x in part)
        assert set(c)<=set('10st')
        for k,l in zip('10st',['hit','wrong','silent','tie']):z[name+l]=100*c[k]/len(part)
        z[name]=z[name+'hit']-z[name+'wrong']
    for k in 'TPJEF':z[k]=z[k+'s']-z[k+'o']
    for x,y in ['JT','JP','PT','TP','FJ']:z[x+y]=z[x]-z[y]
    z['interaction']=z['J']-z['P']-z['T']
    cases.append(z)
with open('cases.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(cases[0]));w.writeheader();w.writerows(cases)
for arm in 'ACWD':
    g=[x for x in cases if x['arm']==arm]
    def avg(k):return st.mean(x[k] for x in g)
    print(arm,'일치, 공통 세기 %, 공통 틱, 단독 틱, 최대오차',*[round(avg(k),4) for k in ['match','mass','both','one']],max(x['err'] for x in g))
    print('조건 정답 반대 침묵 동률 순점수')
    for name in ['R']+[k+m for k in 'TPJEF' for m in 'so']:
        print(name,*[round(avg(name+l),3) for l in ['hit','wrong','silent','tie','']])
    passed={}
    for k in 'R F T P J E JT JP PT TP FJ interaction To Po Jo Eo Fo'.split():
        lim=10 if k=='F' else 50 if k.endswith('o') else 5
        key=k+'wrong' if k.endswith('o') else k
        m=avg(key);e=4.5*st.stdev(x[key] for x in g)/4
        result='지지' if m-e>lim else '기각' if m+e<lim else '미결'
        print(key,f'{m:.4f} [{m-e:.4f}, {m+e:.4f}]',f'>{lim} {result}' if k not in ['J','interaction'] else '기술')
        passed[k]=result=='지지'
    if not (passed['R'] and passed['F'] and avg('match')>=99 and max(x['err'] for x in g)<=1e-5):
        print('기전 보류')
    else:
        for label,keys in [('배분',['P','JT']),('시간별 합',['T','JP']),('한쪽만',['E','FJ']),('배분 우세',['PT']),('총량 우세',['TP'])]:
            print(label,'지지' if all(passed[k] for k in keys) else '기준 미충족')
