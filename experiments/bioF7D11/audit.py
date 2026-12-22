import glob,csv,statistics,collections
from pathlib import Path
assert Path('dev.csv').read_bytes()==Path('ref.csv').read_bytes()
files=sorted(glob.glob('raw/*.csv'))
assert len(files)==32
agg=collections.defaultdict(list)
elig={};scores={};p=set();skips=set()
for f in files:
 it=csv.reader(open(f))
 for row in it:
  kind,s=row[:2]
  assert int(s) in [int(Path(f).stem),int(Path(f).stem)+1]
  if kind=='SKIP':
   skips.add(s);continue
  c=row[2]
  if kind=='P':
   q,i=row[4:6];p.add((s,c,q,i))
   assert row[6]==row[7]
   for j,v in enumerate(row[6:]):
    score,m,l,h=map(float,v.split(':'))
    if j==0:base=m
    assert abs(base+m-l-h)<1e-7 and 0<=l<=min(base,m)+1e-7
    assert scores.setdefault((s,c,i,j),score)==score
   continue
  assert kind=='T'
  rev,q=row[4:6];n,e,z,pos=map(int,row[6:])
  assert n%8==0 and 0<=z<=e<=256 and e-z<=pos<=n*e
  assert elig.setdefault((s,c,q[0]),n)==n
  if q=='F':assert n==elig[s,'0','D']
  if q=='U':assert n==elig[s,'0','U']
  r=next(it)
  assert r[:5]==['R',s,c,rev,'div16']
  a0,a,b,af,bf=map(int,r[5:10])
  init=[scores[s,c,str(i),0]>0 for i in range(4)]
  assert int(r[17])==int(len(set(init))==1)
  assert a0==sum(1<<i for i,x in enumerate(init) if x==(int(rev)^(i//2)^(i%2)))
  J=C=0
  for bit in (1,2,4,8):
   J+=12.5*(bool(af&bit)+bool(bf&bit))
   if bf&bit and not b&bit:C+=12.5
   if a&bit and not a0&bit and all(int(x,16)&bit for x in r[-1]):C+=12.5
  agg[c,q].append((J,C))
N=64-len(skips)
assert len(p)==24*N and len(agg)==14
for g in csv.DictReader(open('groups.csv')):
 c,q=g['wire'],g['rule']
 if c=='0' and q=='F':q='D'
 x=agg[c,q]
 assert len(x)==2*N
 for i,m in enumerate('JC'):assert abs(float(g[m])-statistics.mean(r[i] for r in x))<.000006
print('OK',N,len(p),sum(map(len,agg.values())))
