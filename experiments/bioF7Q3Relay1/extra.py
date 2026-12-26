# 사후 분석. 다른 반복끼리만 대조한다.
import csv,statistics as st,itertools
rows=list(csv.DictReader(open('raw.csv')))
for arm in 'ACWD':
    v=[]
    for seed in range(380000,380016):
        b=[x for x in rows if x['arm']==arm and x['gap']=='18' and int(x['seed'])==seed]
        d=[[],[],[]]
        def target(x):return x['table'][4*int(x['a'])+int(x['b'])]
        for x,y in itertools.combinations(b,2):
            if x['b']!=y['b'] or x['r']==y['r']:continue
            k=0 if x['a']==y['a'] else 1 if target(x)==target(y) else 2
            d[k].append(100*(int(x['trained'])^int(y['trained'])).bit_count()/48)
        m=list(map(st.mean,d))
        v.append(m+[m[2]-m[1],100*sum(x['normal']!=x['cut'] for x in b)/80])
    print(arm,'동일 A / 같은 답 다른 A / 반대 답 거리 %, 거리 차 %p, 직접 차단 판정변경 %')
    for a in zip(*v):
        m=st.mean(a);e=4.5*st.stdev(a)/4
        print(f'{m:.3f} [{m-e:.3f}, {m+e:.3f}]')
