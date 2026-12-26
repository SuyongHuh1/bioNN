# 사후 문항별 전이. 기준은 R이며 분모는 조건별 전체 문항×반복×순열이다.
import csv
data=list(csv.DictReader(open('raw.csv')))
print('조건 개입 판정변경 정답손실 정답획득 정답→오답 오답→정답 (%)')
for h in 'ACWD':
    b=[x for x in data if x['arm']==h]
    for k in ['T','TM','I','IM','J']:
        p=[(x['R'],x[k]) for x in b]
        vals=[sum(a!=c for a,c in p),sum(a=='1' and c!='1' for a,c in p),
              sum(a!='1' and c=='1' for a,c in p),p.count(('1','0')),p.count(('0','1'))]
        print(h,k,*[round(100*i/len(p),3) for i in vals])
