"""원시 점수·마스크를 문항별로 다시 읽어 D6~9의 집계와 대조."""
import csv,glob,statistics as st,collections,math
def items(n):return set(i for i in range(4) if int(n)&(1<<i))
def unpack(v):
 a,b=v.split(':');return a,items(b)
def close(a,b):
 if b is None:assert a==''
 else:assert math.isclose(float(a),b,abs_tol=1e-9)
def key(r):return r['seed'],r['cross'],r['arm'],r['rev']
M={key(r):r for r in csv.DictReader(open('metrics.csv'))}
G={key(r):r for r in csv.DictReader(open('events.csv'))}
count=events=0
for f in glob.glob('raw/*.csv'):
 for r in csv.reader(open(f)):
  if r[0]=='SKIP':continue
  if r[0]=='R':
   k=r[1],r[2],r[4],r[3]
   x=M[k];count+=1
   init,A,B,a,b=map(items,r[5:10])
   safe=[i for i in A-init if all(i in items(int(h,16)) for h in r[-1])]
   close(x['J'],(len(a)+len(b))*100/8)
   close(x['C'],(len(safe)+len(b-B))*100/8)
   close(x['keep'],len(safe)*25);close(x['newB'],len(b-B)*25)
   assert k==prev
   pool=items(first[6])&A-init
   assert [h.split(':')[0] for h in first[7:]]==[h.split(':')[0] for h in last[7:]]
   n=len(first[7:])//2
   for j,metric in enumerate(['dRisk','dRandom']):
    def lost(row):
     return sum(len(pool-unpack(pair)[1]) for pair in row[7+j*n:7+(j+1)*n])
    close(x[metric],100*(lost(last)-lost(first))/(n*len(pool)) if n and pool else None)
   continue
  prev=tuple(r[1:5]);x=M[prev]
  if r[0]=='P':
   if r[5]=='64':first=r
   else:last=r
  if r[0]=='S':
   u=int(r[7]);close(x['act'+r[5]],int(r[6])*100/u if u else None)
  if r[0]=='E':
   i,u,l,h=map(int,r[-4:]);close(x['dEdit'],100*(l/h-i/u) if h and u else None)
  if r[0]=='G':
   events+=1
   g=G[prev]
   y,o,*solos=[[int(h) for h in t.split(':')[1:]] for t in r[6:-2]]
   pred=[x+sum(t-x for t in ts) for x,ts in zip(o,zip(*solos))]
   def answers(arr):
    z=[]
    for j in range(8):
     target=((int(r[4]) if j<4 else int(r[1]))%2+(j%4 in (1,2)))%2
     if int(arr[j]>0)==target:z.append(j)
    return set(z)
   def useful(arr):
    a=answers(o);b=answers(arr)
    return not any(i<4 for i in a-b) and len([i for i in b if i>=4])>len([i for i in a if i>=4])
   assert int(g['missedU'])==(useful(y) and not any(map(useful,solos)) and not useful(pred))
assert count==len(M) and events==len(G)
for r in csv.DictReader(open('groups.csv')):
 for m in ['J','C','keep','newB']:
  close(r[m],st.mean(float(x[m]) for k,x in M.items() if k[1]==r['cross'] and r['arm'] in ('all',k[2])))
print('OK',count,events)
