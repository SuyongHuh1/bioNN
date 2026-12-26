import csv,math
from collections import Counter
rows=list(csv.DictReader(open('raw.csv')))
cases=list(csv.DictReader(open('cases.csv')))
assert len(rows)==15360 and len(cases)==64
assert len(set(c['table'] for c in cases))==8
with open('answers.csv','w') as f:
    print('seed,table,arm,N,R,T,P,J,E,F',file=f)
    for i,c in enumerate(cases):
        sub=rows[i*240:(i+1)*240]
        assert all(all(x[k]==c[k] for k in ['seed','arm','table']) for x in sub)
        for j in range(0,240,3):
            assert len({(x['N'],x['R'],x['total']) for x in sub[j:j+3]})==1
        for x in sub:
            assert 0<=float(x['common'])<=float(x['total'])
            assert int(x['both'])+int(x['one'])<=33
            if x['one']=='0':assert x['F']==x['J'] and x['E']==x['R']
        for k in 'TPJEF':
            val=0
            for j in range(0,240,3):
                triple=sub[j:j+3]
                for x in triple:
                    t=c['table'];a=int(x['a']);d=int(x['d'])
                    # 균형 XOR 표의 행은 동일하거나 완전히 반대다
                    same=t[a*4:a*4+4]==t[d*4:d*4+4]
                    val+=(1 if same else -.5)*{'1':1,'0':-1,'t':0,'s':0}[x[k]]
            assert math.isclose(1.25*val,float(c[k]),abs_tol=1e-10)
        codes=[''.join(x[k] for x in sub[::3 if k in 'NR' else 1]) for k in 'NRTPJEF']
        print(','.join([c['seed'],c['table'],c['arm'],*codes]),file=f)
print('64회로 15360개 교환 쌍 검산 완료')
errors=Counter((x['seed'],x['arm']) for x in rows if float(x['err'])>=1e-5)
print('원래 허용오차 초과',errors)
assert errors=={('382010','W'):10,('382012','W'):6}
wide=list(csv.DictReader(open('wide.csv')))
sub=[x for x in rows if (x['seed'],x['arm']) in errors]
assert len(sub)==len(wide)==480
for f in ['seed','r','b','a','d','N','R','T','P','J','E','F']:
    print(f,sum(x[f]!=y[f] for x,y in zip(sub,wide)))
print('정밀 계산 최대 상대오차',max(float(y['check']) for y in wide))
for k in 'TP':
    print(k,'원본과 정밀 계산 차이',sum(x[k]!=y['c'+k.lower()] for x,y in zip(sub,wide)))
