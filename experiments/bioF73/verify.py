import csv
for s in (26000,26001):
 ref={(r[3],r[4]):r for r in csv.reader(open(f'../bioF71B1/raw/512-2-{s}.csv')) if r[5:7]==['0','1']}
 rows=list(csv.reader(open(f'dev/{s}.csv')))
 assert len(rows)==16 and len(ref)==4
 for r in rows:
  if r[3]=='I':
   t=ref[r[1],r[2]]
   assert r[4:6]+r[8:12]+r[17:]==t[8:12]+t[14:16]+t[17:],(r,t)
print('8 immediate controls matched')
