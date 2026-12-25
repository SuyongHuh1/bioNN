import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1];BEST=sys.argv[2];e=ThreadPoolExecutor(2)
def go(x,s):
    p=subprocess.run([B,str(s),'WD','3']+BEST.split()+x.split(),capture_output=True,text=True,env={**os.environ,'DIAG':'1'});o=p.stdout.splitlines()[-1].split(',');d=[l for l in p.stderr.splitlines() if l[:3]=='SEL'];return 50 if o[2]=='99999' else 100*float(o[4]),o[2]=='99999',100*float(d[0].split()[2]) if d else 0,100*float(o[5])
def show(nm,x,S):
    F=[f.result() for f in [e.submit(go,x,s) for s in S]];n=len(F);print(f'{nm:14s} {sum(f[0] for f in F)/n:5.1f}  침묵 {sum(f[3] for f in F)/n:3.0f} 폭주 {sum(f[1] for f in F)}  갈리는 B {sum(f[2] for f in F)/n:3.0f}%',flush=True)
print('자극 수를 늘림 (시드 12개)')
for a,b in((2,2),(3,2),(4,2),(6,2),(8,2),(2,4),(4,4),(8,4)):show(f'A {a} B {b}',f'NA {a} NB {b}',range(101,113))
print('값 하나씩 0.7배, 1.4배 (시드 8개)')
V=dict(zip(BEST.split()[::2],map(float,BEST.split()[1::2])))
for k,v in V.items():
    for m in(.7,1.4):
        if k=='PC' and v*m>1:continue
        show(f'{k} x{m}',f'{k} {v*m:.4g}',range(101,109))
