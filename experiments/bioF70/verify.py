import csv
n=0
for i in [0,1]:
 d={(int(r['type']),int(r['rev'])):[int(r[c]) for c in ['A0','AB0','B0','edA','edB']] for r in csv.DictReader(open('../bioE3/main%d.csv'%i)) if r['reader']==r['mode']=='0' and int(r['seed'])==20800+i}
 for row in csv.reader(open('dev/%d.csv'%(20800+i))):
  z=list(map(int,row))
  if z[3]==0:
   assert d[z[1],z[2]]==z[12:17],z
   n+=1
assert n==8
print('Verified E3 masks and writes:',n)
