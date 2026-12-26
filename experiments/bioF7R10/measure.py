import csv,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
J=json.load(open('arms.json'));rng=lambda k:range(J[k][0],J[k][1]+1);w=J['new'].split();P=dict(zip(w[::2],map(float,w[1::2])))
X=lambda A:f'WD 3 NA {A} NB 2 NE {(A+4)*48}';C='WD 2 NE 1104'
B={'mem32':'WD 3 BIG 2 NE 960','xor32':'WD 3 BIG 1 NE 672','seq32':'WD 3 BIG 3 NE 960','time':'WD 1 NE 624'}
Q=[('xor','new',A,s,f"{X(A)} {J['new']}") for A in J['sizes'] for s in rng('seeds')]+[('chain','new',0,s,f"{C} {J['new']}") for s in rng('seeds')]
for a,x in J['arms'].items():
    b=J['r9'] if a=='r9' else J['new'];Q+=[(t,a,A,s,f'{e} {b} {x}') for t,A,e in(('xor',8,X(8)),('chain',0,C)) for s in rng('seeds')]
for k in J['vary']:
    for m in J['factors']:Q+=[(t,f'{k}x{m}',A,s,f"{e} {J['new']} {k} {P[k]*m:.5g}") for t,A,e in(('xor',8,X(8)),('chain',0,C)) for s in rng('seeds_vary')]
for a in('new','r9'):Q+=[(t,a,0,s,f'{e} {J[a]}') for t,e in B.items() for s in rng('seeds_big')]
def go(j):
    t,a,A,s,x=j;o=subprocess.run([sys.argv[1],str(s)]+x.split(),capture_output=True,text=True,check=True);L=[l.split(',') for l in o.stdout.splitlines()]
    if any(l[2]=='99999' for l in L):return [[t,a,A,s,'dead',50 if t in('xor','time') else 0,0,1]]
    m=max(int(l[2]) for l in L);return [[t,a,A,s,(l[1]+'.' if t=='seq32' else '')+l[3],100*float(l[4]),100*float(l[5]),0] for l in L if int(l[2])==m and l[1]!='slow']
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,Q))
with open(sys.argv[2] if len(sys.argv)>2 else 'cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('world arm A seed task right silent dead'.split());c.writerows(r for z in Z for r in z)
print(len(Q))
