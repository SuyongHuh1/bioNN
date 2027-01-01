import csv
def read(f):
 return [list(map(int,r)) for r in csv.reader(open(f))]
p={(s,k):v[:4] for s,k,*v in read('../replay/2.csv') if k in [-1,6]}
a={(s,k):v[:3] for s,k,m,*v in read('../abstractA/check.csv') if m==0}
for s,m,*v in read('v.23501'):
 assert m==0 and v[10:14]==p[s,-1] and v[14:]==p[s,6]
for s,m,*v in read('v.25501'):
 assert m==0 and v[2:5]==a[s,0] and v[7:10]==a[s,3]
assert len(read('v.23501'))==len(read('v.25501'))==10
print('K masks passed')
