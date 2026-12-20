import csv
for s in (27000,27001):
 rows=list(csv.reader(open(f'dev/{s}.csv')))
 ref=[r for r in csv.reader(open(f'../bioF71B2/raw/512-{s}.csv')) if r[4].startswith('M')]
 assert len(ref)==8
 for r in ref:
    z=[v for v in rows if v[2:4]==r[2:4] and v[5]==r[4][1]]
    f,=[v for v in z if v[0]=='F']
    assert f[6:10]+[f[14],f[4]]+f[12:14]==r[5:11]+r[12:14]
    path={int(v[6]):int(v[9]) for v in z if v[0]=='E'}
    prev=int(r[5])
    for i in range(1,129):
        prev=path.get(i,prev)
        assert int(r[-2][i-1],16)==prev and (r[-1][i-1]=='1')==(i in path)
print('16 trajectories verified')
