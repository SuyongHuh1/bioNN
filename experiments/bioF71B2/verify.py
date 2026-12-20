import csv
for n in (512,1024):
 for s in (26000,26001):
    rows=list(csv.reader(open(f'../bioF71B1/raw/{n}-2-{s}.csv')))
    count=0
    for r in csv.reader(open(f'dev/{n}-{s}.csv')):
        if r[4]!='L0':continue
        a,b=[z for z in rows if z[3:6]==r[2:4]+['0']]
        assert r[5:14]==b[8:12]+[a[15],b[15],b[14],b[17],b[18]]
        assert r[-2]==b[-1]
        count+=1
    assert count==4
print('16 L0 matches')
