from collect import jobs
import itertools,csv,statistics as st
from collections import Counter
fields='N R T TM I IM J'.split()
cases=[]
raw=list(csv.DictReader(open('raw.csv')))
groups={key:list(g) for key,g in itertools.groupby(raw,lambda x:(x['seed'],x['table'],x['arm']))}
assert list(groups)==jobs
for (seed,table,arm),block in groups.items():
    assert not any(x['r']=='burst' for x in block), '폭주 조건은 기전 판정 보류'
    assert [tuple(int(x[k]) for k in ('r','b','a','rep')) for x in block]==list(itertools.product(range(5),range(4),range(4),range(4)))
    z=dict(seed=seed,table=table,arm=arm)
    for f in fields:
        c=Counter(x[f] for x in block)
        assert set(c)<=set('10st')
        for k,ch in zip(['acc','wrong','silent','tie'],'10st'):z[f+k]=c[ch]*100/len(block)
        z[f]=z[f+'acc']-z[f+'wrong']
    z['match']=100*st.mean(x['R']==x['N'] for x in block)
    def total(k):return sum(float(x[k]) for x in block)
    for k in ['mt','mi','mj']:z[k]=100*total(k)/total('count')
    for k in ['wt','wi','wj','ft','fi']:z[k]=100*total(k)/total('total')
    z['err']=max(abs(float(x[k])-float(x['total']))/max(1e-30,float(x['total'])) for x in block for k in ('wtm','wim'))
    z['restoreT']=100*st.mean(float(x['ft'])>0 for x in block)
    z['restoreI']=100*st.mean(float(x['fi'])>0 for x in block)
    cases.append(z)
with open('cases.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(cases[0]));w.writeheader();w.writerows(cases)
for arm in 'ACWD':
    g=[x for x in cases if x['arm']==arm]
    def avg(k):return st.mean(x[k] for x in g)
    print(arm,'최대 상대오차',max(x['err'] for x in g))
    print(' '.join(f'{k}={avg(k):.3f}' for k in 'match mt mi mj wt wi wj ft fi restoreT restoreI'.split()))
    print('조건 정답 오답 침묵 동률 순점수')
    for f in fields:print(f,*[round(avg(f+k),3) for k in ('acc','wrong','silent','tie','')])
    passed={}
    for f in fields[1:]:
        v=[x['R']-(x[f] if f!='R' else 0) for x in g]
        m=st.mean(v);e=4.5*st.stdev(v)/4
        result='지지' if m-e>5 else '기각' if m+e<5 else '미결'
        print('R' if f=='R' else 'R−'+f,f'{m:.3f} [{m-e:.3f}, {m+e:.3f}] {result}')
        passed[f]=result=='지지'
    if avg('match')<99 or max(x['err'] for x in g)>1e-5 or not passed['R']:print('기전 판정 보류')
    else:
        for label,keys in [('시각',['T','TM']),('세포',['I','IM']),('동일 지연 세포',['I','IM','J'])]:
            print(label,'지지' if all(passed[k] for k in keys) else '기준 미충족')
