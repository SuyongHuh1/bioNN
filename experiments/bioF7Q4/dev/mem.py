import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1];S=eval(sys.argv[2]);V=os.environ['BEST'].split();e=ThreadPoolExecutor(2)
def go(x,s):
    d=dict(zip(x.split()[::2],x.split()[1::2]));sz=int(d.get('SZ',48));o=2 if d['BIG']=='1' else int(d.get('OUT',8))
    p=subprocess.run([B,str(s),'KN','1','CAP','120','SZ',str(sz),'NE',str((12+o)*sz+100)]+V+x.split(),capture_output=True,text=True);r={l.split(',')[3]:l.split(',') for l in p.stdout.splitlines()};y=[l.split()[1:] for l in p.stderr.splitlines() if l[:4]=='YSEL'];return r,[float(v) for v in y[-1]] if y else [0]*4
F={(x,s):e.submit(go,x,s) for x in sys.argv[3:] for s in S}
for x in sys.argv[3:]:
    R=[F[x,s].result() for s in S];n=len(R);m=lambda k,c:100*sum(float(r[0][k][c]) if k in r[0] else 0 for r in R)/n
    print(f'{x:40s} 겪음 {m("seen",4):5.1f} 침묵 {m("seen",5):3.0f} 폭주 {sum(r[0]["seen"][2]=="99999" for r in R)}'+(f' 처음 {m("new",4):.0f}' if any('new' in r[0] for r in R) else '')+' | 무리마다 켜지는 세포, 제 조합, 남의 조합, 모두 '+' '.join(f'{sum(r[1][i] for r in R)/n:.2f}' for i in range(4)),flush=True)
