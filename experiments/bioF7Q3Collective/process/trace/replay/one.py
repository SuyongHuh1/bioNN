import csv,statistics as st,math
def ci(xs):
 x=list(xs)
 return '%.3f ± %.3f'%(st.mean(x),1.96*st.stdev(x)/len(x)**.5)
rows=list(csv.reader(open('1.csv')))
old={(int(r['seed']),int(r['arm'])):int(r['final']) for r in csv.DictReader(open('../allocation/spacing.csv'))}
assert len(rows)==500
for i,r in enumerate(rows,23001):
 assert int(r[0])==i and int(r[12])==old[i,0] and int(r[43])==old[i,2]
def n(r,k):return int(r[k]).bit_count()
for k in [1,12,43,44,45,46]:
 print(k,ci(n(r,k) for r in rows))
for j in range(5):
 def phi(r):
  return sum((n(r,12+(k|1<<j))-n(r,12+k))/(5*math.comb(4,k.bit_count())) for k in range(32) if not k>>j&1)
 print('UWCRb'[j],*[ci(float(r[k]) for r in rows) for k in (2+j*2,3+j*2)],ci(phi(r) for r in rows),ci(n(r,43)-n(r,43-(1<<j)) for r in rows))
