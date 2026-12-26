import csv,statistics
data=list(csv.DictReader(open('raw.csv')))
cases=list(csv.DictReader(open('cases.csv')))
assert len(data)==20480 and len(cases)==64
with open('answers.csv','w') as out:
    print('seed,arm,N,R,T,TM,I,IM,J',file=out)
    for i,row in enumerate(cases):
        b=data[320*i:320*i+320]
        assert all(x['arm']==row['arm'] and x['seed']==row['seed'] for x in b)
        for j in range(0,320,4):
            assert len({tuple(x[k] for k in ('N','R','total','count')) for x in b[j:j+4]})==1
        answers=[]
        for k in ['N','R','T','TM','I','IM','J']:
            code=''.join(x[k] for x in b[::4 if k in ('N','R') else 1])
            answers.append(code)
            assert (code.count('1')-code.count('0'))*100/len(code)==float(row[k])
        print(','.join([row['seed'],row['arm'],*answers]),file=out)
        assert all(0<=int(x[k])<=int(x['count']) for x in b for k in ['mt','mi','mj'])
        assert all(abs(float(x[k])-float(x['total']))<=1e-5*float(x['total']) for x in b for k in ['wtm','wim'])
print('검산 완료')
