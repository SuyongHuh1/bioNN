import sys,random,subprocess,os,json
from concurrent.futures import ThreadPoolExecutor,as_completed
B="WD 3 TH 1.327 W0 0.03405 TX 3.333 TA 3.423 TB 6.256 PC 0.7865 DM 9.981 GL 0.01652 TS 55.93 HR 0 "
def go(x,A,s,k=2,exe='/tmp/r9'):
    o=subprocess.run([exe,str(s)]+(B+f"NA {A} NB 2 SZ {24*k} NE {(A+4)*24*k} SC {1/k} "+x).split(),capture_output=True,text=True,env={**os.environ,'DIAG':'1'})
    q=o.stdout.splitlines()[-1].split(',')
    if q[2]=='99999':return dict(r=50,dead=1)
    e={l.split()[0]:l.split()[1:] for l in o.stderr.splitlines()}
    return dict(r=round(100*float(q[4])),sil=round(100*float(q[5])),race=round(100*float(e['RACE'][0])),nB=float(e['RACE'][2]),nR=float(e['RACE'][3]),lin=round(100*float(e['LIN'][2])),rat=float(e['LIN'][3]))
def one(x):
    v=[]
    for A,s in((4,1),(8,1),(2,1),(6,1),(4,2),(8,2),(2,2),(6,2)):
        z=go(x,A,s);v.append((A,z))
        if max(z['r'],z.get('race',0))<68:break
    return x,v
def show(L):
    with ThreadPoolExecutor(2) as e:
        for q in as_completed([e.submit(one,x) for x in L]):
            x,v=q.result();print(len(v),min(max(z['r'],z.get('race',0)) for _,z in v),' '.join(f"A{A}:{z['r']}/{z.get('race','-')}s{z.get('sil','-')}b{z.get('nB','-')}r{z.get('nR','-')}x{z.get('rat','-')}" for A,z in v),'|',x,flush=True)
if __name__=='__main__':
    random.seed(int(sys.argv[1]));C=random.choice
    show([f"NEWR 1 ES {C([.3,.4,.5,.65,.9])} VT {C([1,2,3,6])} GI {C([1,2,4,8])} GE {C([1,2,4])} TF {C([40,150,600,2000])} FA {C([.1,.26,.6])} ETA {C([.03,.06,.15])} DP {C([.005,.02,.06])} NOI {C([.02,.08,.15])} EP {C([0,.5,.9])}" for _ in range(int(sys.argv[2]))])
