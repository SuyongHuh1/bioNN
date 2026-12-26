# 처음 보는 조합에서 나은 쪽으로 옮겨 가며 찾기. python3 climb_new.py 실행파일 뽑기시드 초 "고정 스위치" "출발값"
import random,subprocess,sys,time,math
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1];random.seed(int(sys.argv[2]));end=time.time()+float(sys.argv[3]);FX=sys.argv[4].split();ST=sys.argv[5].split();ST=dict(zip(ST[::2],map(float,ST[1::2])))
R=dict(TH=(.8,4),W0=(.005,.3),TX=(1.5,12),TA=(1.5,6),TB=(6,30),PC=(.2,1),DM=(6,30),ES=(.25,1),VT=(2,20),GI=(.1,4),GE=(.5,12),TF=(15,800),FA=(.03,3),ETA=(.01,.4),DP=(.003,.3),NOI=(.005,.3),EP=(.05,1.2),EB=(.0003,.2),TB2=(2,40),GL=(.001,1),TS=(20,300),HR=(.0003,.1),HP=(.0005,.02),HX=(.2,5))
keys=[k for k in R if k in ST or k in('EB','TB2')]
if len(sys.argv)>6:keys=[k for k in keys if k not in sys.argv[6].split(',')]
clip=lambda k,v:min(R[k][1],max(R[k][0],v))
draw=lambda:{k:math.exp(random.uniform(math.log(R[k][0]),math.log(R[k][1]))) for k in keys}
def mut(p,s):
    q=dict(p)
    for k in random.sample(keys,random.choice([1,2,4])):q[k]=clip(k,q[k]*math.exp(random.gauss(0,s)))
    return q
base={k:clip(k,ST.get(k,{'EB':.005,'TB2':10}.get(k,1))) for k in keys}
arg=lambda p:' '.join(f'{k} {v:.4g}' for k,v in p.items())
def ev(p):
    A=[]
    for s in(1,2,3):
        try:o=subprocess.run([B,str(s),'WD','3','BIG','1']+FX+arg(p).split(),capture_output=True,text=True,timeout=40)
        except Exception:return -1,[]
        r={l.split(',')[3]:l.split(',') for l in o.stdout.splitlines()}
        if 'new' not in r:return -1,[]
        L=[l.split() for l in o.stderr.splitlines() if l.startswith('LINK')][0];a1,a0=float(L[2]),float(L[3]);sel=(a1-a0)/(a1+a0+.002)
        A.append([float(r['seen'][4]),float(r['new'][4]),sel,a1,a0,float(r['seen'][6])])
        if s==1 and A[0][0]<.5:break
    m=[sum(c)/len(c) for c in zip(*A)];g=max(0,m[2])*min(1,m[3]/.03);return m[0]+.5*g+3*max(0,m[1]-.5)-(.5 if len(A)<3 else 0),m
pool=[];n=0
with ThreadPoolExecutor(2) as e:
    while time.time()<end:
        C=[(mut(base,.5) if random.random()<.7 else draw()) if len(pool)<16 or random.random()<.1 else mut(random.choice(pool[:12])[1],random.choice([.1,.4])) for _ in range(12)]
        for p,r in zip(C,e.map(ev,C)):
            n+=1
            if r[0]>-1:pool.append((r[0],p,r[1]))
        pool.sort(key=lambda x:-x[0]);pool=pool[:40]
print('회로',n)
for s,p,m in pool[:5]:print(f'점수 {s:.2f} 겪음 {m[0]:.2f} 처음 {m[1]:.2f} 가림 {m[2]:.2f} (같은 {m[3]:.3f} 다른 {m[4]:.3f}) |',arg(p))
