import csv,collections,statistics,math
def read(name):return list(csv.DictReader(open(name+'.csv')))
raw=read('raw')
cases=read('cases')
assert len(raw)==10240 and len(cases)==128
assert set(collections.Counter(x['table'] for x in cases).values())=={16}
for i,c in enumerate(cases):
    b=raw[80*i:80*i+80]
    assert all(all(x[k]==c[k] for k in ['seed','arm','gap','table']) for x in b)
    assert sum(x['normal']=='1' for x in b)*1.25==float(c['acc'])
    for f,k in [('initial','before'),('trained','after')]:
        counts=[]
        for j in range(4):
            p=[[sum((int(x[f])>>bit)&1 for x in b if int(x['a'])==a and int(x['b'])==j) for a in range(4)] for bit in range(48)]
            for v in p:
                within=sum(2*n*(5-n) for n in v)/80
                across=sum(n*(5-m)+m*(5-n) for a,n in enumerate(v) for d,m in enumerate(v) if a!=d)/300
                counts.append((within,across))
        # 반복 번호가 같은 타 A 비교를 제외한 거리로 다시 계산
        paired=sum((int(x[f])^int(y[f])).bit_count() for x in b for y in b if x['r']==y['r'] and x['b']==y['b'])/(80*3*48)
        within,across=map(statistics.mean,zip(*counts))
        assert math.isclose(100*((5*across-paired)/4-within),float(c[k]),abs_tol=1e-9)
    if c['gap']=='18':
        assert sum(x['normal']==x['d'+x['a']] for x in b)*1.25==float(c['replay'])
        assert sum(x['d'+str(j)]=='0' for x in b for j in range(4) if x['table'][4*j+int(x['b'])]!=x['table'][4*int(x['a'])+int(x['b'])])*.625==float(c['donor'])
print('검산 완료')
