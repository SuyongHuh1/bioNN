import csv
n=0
for s in [24000,24001]:
 d={tuple(r[:3]):r[10:11]+r[12:17] for r in csv.reader(open('../bioF70/confirm/%d.csv'%s)) if r[3]=='0'}
 for r in csv.reader(open('dev/%d.csv'%s)):
  assert r[3:9]==d[tuple(r[:3])],r
  n+=1
assert n==8
print('verified',n)
