from pathlib import Path
import sys
sys.argv=['stats.py','3']
s=Path('stats.py').read_text().replace("f's{stage}.csv'","'window.csv'").replace('3:70','3:12')
exec(s)
D=defaultdict(dict)
for seed,m,d,x,n,b,e,w in csv.reader(open('alloc.csv')):
 i,m,d,n,b,e,w=map(int,(seed,m,d,n,b,e,w))
 assert n+b==12 and e+w<=12 and i not in D[m,d,x]
 D[m,d,x][i]=[n,b,e,w,100*(b+e+w==0)]
assert len(D)==60
print('mode dim threshold allocated merged splitRequests wrong perfect%')
for k,a in D.items():
 assert len(a)==100
 print(*k,fmt(map(mean,zip(*a.values()))))
ref={(r[0],r[3],r[5],r[7]):r for r in csv.reader(open('s3.csv')) if r[6]=='12' and r[4]=='1'}
match=0
for r in csv.reader(open('window.csv')):
 k=(r[0],r[3],r[5],r[7])
 if k in ref:
    assert r[16:]==ref[k][16:]
    match+=1
assert match==7200
print('7200 paired start distances verified')
