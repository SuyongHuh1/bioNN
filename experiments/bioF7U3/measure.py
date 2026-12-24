import json,subprocess,sys,csv,numpy as np
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));exe=sys.argv[1];S=range(int(sys.argv[2]),int(sys.argv[3])+1) if len(sys.argv)>3 else range(K['seeds'][0],K['seeds'][1]+1);pre=sys.argv[4] if len(sys.argv)>4 else ''
bits=lambda s:np.frombuffer(s.encode(),np.uint8)-48.
def four(R):return np.array([[v>=np.sort(r)[4] for v in r] for r in R]) # 큰 넷
def mix(V):
    """켜짐이 무엇으로 정해지나: 첫 자극만, 둘째 자극만, 조합 고유(%), 한 자극만 따르는 세포 / 켜짐이 달라지는 세포"""
    T=np.array([bits(v[8])/8 for v in V]).reshape(8,4,-1);m=T.mean((0,1));a=4*((T.mean(1)-m)**2).sum(0);b=8*((T.mean(0)-m)**2).sum(0);t=((T-m)**2).sum((0,1));on=t>.3
    return 100*a.sum()/t.sum(),100*b.sum()/t.sum(),100*(t-a-b).sum()/t.sum(),int((np.maximum(a,b)[on]>.95*t[on]).sum()),int(on.sum())
def mlp(A,Y,X,shrink,g,H=64,steps=6000,lr=.01):
    """기준: 보통의 역전파로 배우는 두 층 회로 (Adam). shrink는 연결을 줄이는 압력"""
    P=[g.normal(0,.3,(H,16)),np.zeros(H),g.normal(0,.3,(H,8)),np.zeros(8)];m=[0*p for p in P];v=[0*p for p in P]
    for t in range(1,steps+1):
        z=np.tanh(A@P[0].T+P[1]);e=(z@P[2]+P[3]-Y)/len(Y);d=(e@P[2].T)*(1-z*z);G=[d.T@A+shrink*P[0],d.sum(0),z.T@e+shrink*P[2],e.sum(0)]
        for k in range(4):m[k]=.9*m[k]+.1*G[k];v[k]=.999*v[k]+.001*G[k]**2;P[k]=P[k]-lr*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
    return np.tanh(X@P[0].T+P[1])@P[2]+P[3]
def go(j):
    s,w,a=j;o=subprocess.run(f"ulimit -s 65536; {exe} {s} {K['base']} {K['world'][w]} {K['arms'][a]}",shell=True,executable='/bin/bash',capture_output=True,text=True,check=True).stdout
    Q=[l.split(',') for l in o.splitlines()];V={}
    for q in Q:
        if q[0]=='V' and q[4] in('0','4096'):V.setdefault(tuple(q[1:5]),[]).append(q)
    R=[[w,a,*q[1:12]] for q in Q if q[0]=='U'];M=[[w,a,*k,*(f'{x:.2f}' for x in mix(v))] for k,v in V.items()] if a in('quiet','read') else [];C=[]
    if a=='read':
        for k,v in V.items():
            if k[1]!='0' or k[3]!='0':continue
            h=np.array([q[6]=='1' for q in v]);Y=np.array([bits(q[9]) for q in v]);X=np.array([bits(q[11]) for q in v])*2-1;z={'mean':[np.tile(Y[~h].mean(0),(32,1))+1e-9*np.arange(8)]}
            for n,d in(('backprop',0),('backprop_shrink',.001)):z[n]=[mlp(X[~h],Y[~h],X,d,np.random.default_rng([s,int(k[2]),i])) for i in range(5)]
            for n,L in z.items():
                r=[[(p==(Y>.5)).all(1)[u].mean() if f else (p==(Y>.5))[u].mean() for u in(~h,h) for f in(1,0)] for p in map(four,L)];C.append([w,n,s,k[2],*(f'{x:.4f}' for x in np.mean(r,0))])
    return R,M,C
with ThreadPoolExecutor(2) as e:Z=list(e.map(go,[(s,w,a) for s in S for w in K['world'] for a in K['arms']]))
for i,(f,h) in enumerate((('cases.csv','world arm seed wiring task limit seen_whole seen_scene seen_lines new_whole new_scene new_lines edits'),('mix.csv','world arm seed wiring task limit first second combo pure active'),('reference.csv','world method seed task seen_whole seen_lines new_whole new_lines'))):
    with open(pre+f,'w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow(h.split());c.writerows(r for z in Z for r in z[i])
