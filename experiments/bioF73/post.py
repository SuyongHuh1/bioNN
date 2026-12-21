import csv,glob
from collections import Counter,defaultdict
pc=int.bit_count
cases=defaultdict(set)
counts=defaultdict(Counter)
for p in sorted(glob.glob('raw/*.csv')):
 for r in csv.reader(open(p)):
  arm=r[3]
  A,B,f,g,a,b=map(int,r[4:10])
  if pc(A)<3:continue
  t=counts[arm]
  t['eligible']+=1
  t['A_final']+=a==A
  t['B_up']+=pc(b)>pc(B)
  t['A_cont']+=a==A and len(set(r[-1]+format(A,'x')))==1
  t['A_down']+=pc(a)<pc(A)
  t['A_delta']+=pc(a)-pc(A)
  t['B_delta']+=pc(b)-pc(B)
  if a==A and pc(b)>pc(B) and int(r[18]) and len(set(r[-1]+format(A,'x')))==1:cases[arm].add(tuple(r[:3]))
for t in 'IKCX':
 print(t,dict(counts[t]),sorted(cases[t]))
print('K/C shared',len(cases['K']&cases['C']))
