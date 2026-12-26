import csv,json,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
J=json.load(open('arms.json'));rng=lambda k:range(J[k][0],J[k][1]+1);P=dict(zip((J['base']+' '+J['pass']).split()[::2],map(float,(J['base']+' '+J['pass']).split()[1::2])))
Q=[]
for a,(b,x,S) in J['arms'].items():Q+=[('xor',a,A,s,f"WD 3 NA {A} NB 2 NE {(A+4)*48} {J['base']} {J[b]} {x}") for A in S for s in rng('seeds')]
for k in J['vary']:
    for m in J['factors']:Q+=[('vary',f'{k}x{m}',A,s,f"WD 3 NA {A} NB 2 NE {(A+4)*48} {J['base']} {J['pass']} {k} {P[k]*m:.5g}") for A in(4,8) for s in rng('seeds_vary')]
for a in('pass','fixed'):
    for t,x in(('mem32','WD 3 BIG 2 NE 960'),('xor32','WD 3 BIG 1 NE 672'),('seq32','WD 3 BIG 3 NE 960'),('time','WD 1 NE 624'),('chain','WD 2 NE 1104')):Q+=[(t,a,0,s,f"{x} {J['base']} {J[a]}") for s in rng('seeds_big')]
def go(j):
    t,a,A,s,x=j;o=subprocess.run([sys.argv[1],str(s)]+x.split(),capture_output=True,text=True,check=True,env={**os.environ,'DIAG':'1'});L=[l.split(',') for l in o.stdout.splitlines()];dead=any(l[2]=='99999' for l in L)
    if t in('xor','vary'):
        q=L[-1]
        if dead:return [[t,a,A,s,'right',50,0,'','','',1]]
        e={l.split()[0]:l.split()[1:] for l in o.stderr.splitlines()};return [[t,a,A,s,'right',100*float(q[4]),100*float(q[5]),e['RACE'][2],e['LIN'][3],round(100*float(e['RACE'][0]),2),0]]
    if dead:return [[t,a,A,s,k,50 if t=='time' else 0,0,'','','',1] for k in {'mem32':['seen'],'xor32':['seen','new'],'seq32':['after1.b1','all.b1','all.b4'],'time':['order','gap','length'],'chain':[f'step{i}' for i in range(1,7)]}[t]]
    m=max(int(l[2]) for l in L);r=[]
    for l in L:
        if int(l[2])!=m or l[1]=='slow':continue
        k=l[1]+'.'+l[3] if t=='seq32' else l[3]
        if t=='seq32' and k not in('after1.b1','all.b1','all.b4'):continue
        r.append([t,a,A,s,k,100*float(l[4]),100*float(l[5]),'','','',0])
    return r
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,Q))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('world arm A seed task right silent packet ratio race dead'.split());c.writerows(r for z in Z for r in z)
