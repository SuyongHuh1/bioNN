import csv,glob
def raw():
 d={}
 for f in glob.glob('../bioE3/main*.csv'):
  for r in csv.DictReader(open(f)):
   if r['reader']=='0':d[tuple(int(r[k]) for k in ('seed','type','rev','mode'))]=tuple(int(r[k]) for k in ('A0','AB0','B0','edB'))
 return d
d=raw()
def check(folder):
 count=hits=0
 for f in glob.glob(folder+'/*.csv'):
  for row in csv.reader(open(f)):
   s,t,r,n,a,*rest=map(int,row[:11])
   for m in range(2):
    ab,b,ed=rest[m*3:m*3+3]
    assert (a,ab,b,ed)==d[s,t,r,m]
    hits+=ab==b==15
    count+=1
 print(folder,count,hits)
 return count,hits
assert check('tests')==(64,9)
assert check('dev')[0]==16
