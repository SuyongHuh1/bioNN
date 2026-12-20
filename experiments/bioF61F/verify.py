import csv,glob
orig={}
for f in glob.glob('../bioE3/main*.csv'):
 for r in csv.DictReader(open(f)):
  if r['reader']==r['mode']=='0':orig[r['seed'],r['type'],r['rev']]=[r[x] for x in ['A0','AB0','B0','edB']]
n=0
for f in glob.glob('dev/*.csv'):
 for r in csv.reader(open(f)):
  if r[3]=='0':
   assert orig[tuple(r[:3])]==r[4:8],r
   n+=1
assert n==8
print('C0 matches',n)
