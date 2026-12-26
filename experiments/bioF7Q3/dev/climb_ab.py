# 자극이 많은 xor에서 나은 쪽으로 옮겨 가며 찾기. python3 climb_ab.py 실행파일 뽑기시드 초 "고정 스위치"
import random,subprocess,sys,time,math
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1];random.seed(int(sys.argv[2]));end=time.time()+float(sys.argv[3]);FX=sys.argv[4].split()
R=dict(TH=(.8,12),W0=(.02,.8),GI=(.05,8),ETA=(.005,.3),TX=(1.5,12),FA=(.2,6),TF=(5,60),HP=(.0002,.02),HR=(.0003,.1),TA=(1.5,6),TB=(6,30),PC=(.1,1),NOI=(.02,.6),DP=(.0005,.5),GL=(.01,3),TS=(20,300),DM=(8,30),HX=(.2,5))
draw=lambda:{k:math.exp(random.uniform(math.log(a),math.log(b))) for k,(a,b) in R.items()}
def mut(p,s):
    q=dict(p)
    for k in random.sample(list(R),random.choice([1,2,4])):a,b=R[k];q[k]=min(b,max(a,q[k]*math.exp(random.gauss(0,s))))
    return q
arg=lambda p:' '.join(f'{k} {v:.4g}' for k,v in p.items())
BEST="TH 1.327 W0 0.03405 GI 1.156 ETA 0.173 TX 3.333 FA 0.2625 TF 37.23 HP 0.005106 HR 0.1 TA 3.423 TB 6.256 PC 0.7865 NOI 0.02 DP 0.0583 GL 0.01652 TS 55.93 DM 9.981 HX 2".split()
START=dict(zip(BEST[::2],map(float,BEST[1::2])));SZ=48
def one(p,a,b,s):
    try:o=subprocess.run([B,str(s),'WD','3','NA',str(a),'NB',str(b),'SZ',str(SZ),'KN','1','NE',str((a+b+2)*SZ+100),'CAP','120']+arg(p).split()+FX,capture_output=True,text=True,timeout=60).stdout.splitlines()[-1].split(',')
    except Exception:return None
    return None if o[2]=='99999' else float(o[4])-.05*float(o[5])
def ev(p):
    a=[]
    for ab in((2,4,1),(4,2,1),(4,4,1),(2,4,2),(4,2,2),(4,4,2)):
        v=one(p,*ab)
        if v is None:return -1,[]
        a.append(v)
        if len(a)==1 and v<.56:return v/10,a
        if len(a)==3 and sum(a)<1.9:return sum(a)/6,a
    return sum(a)/6,a
pool=[];n=0
with ThreadPoolExecutor(2) as e:
    while time.time()<end:
        C=[(mut(START,.5) if random.random()<.5 else draw()) if len(pool)<20 or random.random()<.12 else mut(random.choice(pool[:12])[1],random.choice([.1,.4])) for _ in range(16)]
        for p,r in zip(C,e.map(ev,C)):
            n+=1
            if r[0]>0:pool.append((r[0],p,r))
        pool.sort(key=lambda x:-x[0]);pool=pool[:40]
print('회로',n,'점수>.7',sum(x[0]>.7 for x in pool))
for s,p,r in pool[:4]:print(f'점수 {s:.3f} 2x4 {50*(r[1][0]+r[1][3]):.0f} 4x2 {50*(r[1][1]+r[1][4]):.0f} 4x4 {50*(r[1][2]+r[1][5]):.0f} |' if len(r[1])==6 else f'{s:.3f}',arg(p))
