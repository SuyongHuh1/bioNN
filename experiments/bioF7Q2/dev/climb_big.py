# 큰 세계에서 나은 쪽으로 옮겨 가며 찾기(외우기와 겪은 xor의 평균). python3 climb_big.py 실행파일 뽑기시드 초 "고정 스위치" "출발값"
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
def ev(p):
    a=[]
    for w,s in((2,1),(1,1),(2,2),(1,2)):
        try:o=subprocess.run([B,str(s),'BIG',str(w)]+arg(p).split()+FX,capture_output=True,text=True,timeout=60).stdout.splitlines()
        except Exception:return -1,0,0,1
        r={l.split(',')[3]:l.split(',') for l in o}
        if r['seen'][2]=='99999':return -1,0,0,1
        a.append((w,float(r['seen'][4]),float(r['new'][4]) if 'new' in r else 0,float(r['seen'][6])))
        if len(a)==2 and a[0][1]<.2:return .01+a[0][1]/9,a[0][1],a[1][1],a[0][3]
    me=(a[0][1]+a[2][1])/2;xo=(a[1][1]+a[3][1])/2;return (me+xo)/2,me,xo,(a[0][3]+a[2][3])/2
START=dict(zip(sys.argv[5].split()[::2],map(float,sys.argv[5].split()[1::2]))) if len(sys.argv)>5 else None
pool=[];n=0
with ThreadPoolExecutor(2) as e:
    while time.time()<end:
        C=[(mut(START,.5) if START and random.random()<.7 else draw()) if len(pool)<16 or random.random()<.08 else mut(random.choice(pool[:12])[1],random.choice([.1,.4])) for _ in range(16)]
        for p,r in zip(C,e.map(ev,C)):
            n+=1
            if r[0]>0:pool.append((r[0],p,r))
        pool.sort(key=lambda x:-x[0]);pool=pool[:40]
print('회로',n)
for s,p,r in pool[:4]:print(f'점수 {s:.3f} 외우기 {r[1]:.2f} xor겪음 {r[2]:.2f} 갈림 {r[3]:.2f} |',arg(p))
