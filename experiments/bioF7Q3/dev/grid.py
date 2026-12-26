import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1];S=eval(sys.argv[2]);AB=eval(sys.argv[3]);A=sys.argv[4:]
BEST=os.environ["BEST"]
def go(x,ab,s):
    d=dict(zip(x.split()[::2],x.split()[1::2]));sz=int(d.get('SZ',24));ne=(ab[0]+ab[1]+2)*sz+int(d.pop("FREE",100));x=' '.join(k+' '+v for k,v in d.items())
    p=subprocess.run([B,str(s),'WD','3','NA',str(ab[0]),'NB',str(ab[1]),'NE',str(ne)]+BEST.split()+x.split(),capture_output=True,text=True,env={**os.environ,'DIAG':'1'});o=p.stdout.splitlines()[-1].split(',');q=[l for l in p.stderr.splitlines() if l[:3]=='SEL']
    return 100*float(o[4]),100*float(o[5]),o[2]=='99999',100*float(q[0].split()[2]) if q else 0
if __name__=='__main__':
    e=ThreadPoolExecutor(2);F={(x,ab,s):e.submit(go,x,ab,s) for x in A for ab in AB for s in S}
    for x in A:
        o=f'{x:26s}'
        for ab in AB:
            R=[F[x,ab,s].result() for s in S];n=len(R);o+=f' | {ab[0]}x{ab[1]} {sum(r[0] for r in R)/n:5.1f} 침묵{sum(r[1] for r in R)/n:3.0f} 폭주{sum(r[2] for r in R)} 갈림{sum(r[3] for r in R)/n:3.0f}'
        print(o,flush=True)
