# 나은 쪽으로 옮겨 가며 찾기. python3 climb.py 실행파일 뽑기시드 초 "고정 스위치"
import random,subprocess,sys,time,math
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1];random.seed(int(sys.argv[2]));end=time.time()+float(sys.argv[3]);FX=sys.argv[4].split()
R=dict(TH=(.8,12),W0=(.02,.8),GI=(.05,8),ETA=(.005,.3),TX=(1.5,12),FA=(.2,6),TF=(5,60),HP=(.001,.03),HR=(.0003,.1),TA=(1.5,6),TB=(6,30),PC=(.1,1),NOI=(.02,.6),DP=(.0005,.5),GL=(.01,3),TS=(20,300),DM=(8,30))
draw=lambda:{k:math.exp(random.uniform(math.log(a),math.log(b))) for k,(a,b) in R.items()}
def mut(p,s):
    q=dict(p)
    for k in random.sample(list(R),random.choice([1,2,4])):a,b=R[k];q[k]=min(b,max(a,q[k]*math.exp(random.gauss(0,s))))
    return q
arg=lambda p:' '.join(f'{k} {v:.4g}' for k,v in p.items())
def ev(p,S=(1,2,3)):
    a=[]
    for s in S:
        try:o=subprocess.run([B,str(s),'WD','3']+arg(p).split()+FX,capture_output=True,text=True,timeout=40).stdout.splitlines()[-1].split(',')
        except Exception:return -1,0,0,1
        if o[2]=='99999':return -1,0,0,1
        a.append([float(o[4]),float(o[5]),float(o[6]),float(o[-1])])
    m=[sum(c)/len(c) for c in zip(*a)];return m[0]-.1*m[1]+.0005*min(100,m[3]),m[0],m[2],m[3]
pool=[];n=0
with ThreadPoolExecutor(2) as e:
    while time.time()<end:
        C=[draw() if len(pool)<20 or random.random()<.1 else mut(random.choice(pool[:12])[1],random.choice([.1,.4])) for _ in range(16)]
        for p,r in zip(C,e.map(ev,C)):
            n+=1
            if r[0]>0:pool.append((r[0],p,r))
        pool.sort(key=lambda x:-x[0]);pool=pool[:40]
print('회로',n)
for s,p,r in pool[:4]:print(f'점수 {s:.3f} 맞힘 {r[1]:.2f} 남는세포끔 {r[2]:.2f} 한조합 {r[3]:.0f} |',arg(p))
