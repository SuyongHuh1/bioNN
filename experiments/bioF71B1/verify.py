import csv
for s in (25000,25001):
    rows=list(csv.reader(open(f'dev/{s}.csv')))
    for row in csv.reader(open(f'../bioF71A/confirm/{s}.csv')):
        _,t,r,_,a,ab,b,wa,wb,pa,_,net,active,*_=map(int,row)
        u,v=[list(map(int,z[:-1])) for z in rows if list(map(int,z[3:6]))==[t,r,0]]
        assert [u[8],v[10],v[11],u[15],v[15],v[17],v[18],v[9]]==[a,ab,b,wa,wb,net,active,15^(pa>>4)^(9 if s%2 else 6)]
print('8 L0 matches')
