import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1];S=eval(sys.argv[2]);base=sys.argv[3].split();e=ThreadPoolExecutor(2)
def go(x,s):
    o=subprocess.run([B,str(s),'WD','3','BIG','1','NE','672']+base+x.split(),capture_output=True,text=True);r={l.split(',')[3]:l.split(',') for l in o.stdout.splitlines()};L=[l for l in o.stderr.splitlines() if l.startswith('LINK')];return r,L[0].split() if L else None
F={(x,s):e.submit(go,x,s) for x in sys.argv[4:] for s in S}
for x in sys.argv[4:]:
    R=[F[x,s].result() for s in S];ok=[r for r in R if 'new' in r[0]];n=max(1,len(ok));m=lambda k,c:100*sum(float(r[0][k][c]) for r in ok)/n;l=lambda i:sum(float(r[1][i]) for r in ok)/n
    print(f'{x:44s} 겪음 {m("seen",4):5.1f} (침묵 {m("seen",5):3.0f}) 처음 {m("new",4):5.1f} (침묵 {m("new",5):3.0f}) 폭주 {len(R)-len(ok)} | A 같은 {l(2):.4f} 다른 {l(3):.4f} 떠오름 {l(-5) if ok else 0:.0f} {l(-3) if ok else 0:.0f} {l(-1) if ok else 0:.0f}',flush=True)
