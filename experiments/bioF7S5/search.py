import random,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
# 개발용 훑기. python3 search.py 개수 난수 "과제 과제" 남길수
n,rs,T,keep=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3].split(),int(sys.argv[4]);R=open('r10.txt').read().split()+['DLY','0'];q=random.Random(rs);c=q.choice
def cfg():
    x=dict(LOC=1,spare=300,INW=c([.3,.5,.8]),INP=c([.1,.2]),EPI=c([.1,.2,.3,.45]),PAYI=c([.005,.01,.015,.025,.035]),FA=c([.13,.3,.6]),TF=c([40,150]),IL=c([.1,.35,.6]),SC2=c([.3,.6,1.2,2.4]),GI2=c([.1,.3]))
    x['AG2']=c([1.5,3,6,10]);x.update(c([dict(AGE=.5,SC=8),dict(AGE=.5,SC=8),dict(AGE=.8,SC=10)]))
    if q.random()<.15:x.update(BR=1,TB=c([8,20,40]),BT=round(1*8**q.random(),2),PT=c([6,12,24]),PR=c([40,100,200]),PG=round(.05*8**q.random(),3))
    return ' '.join(f'{k} {v}' for k,v in x.items())
def run(x,t,s):
    o=subprocess.run(['./battery',str(s),t]+R+x.split(),capture_output=True,text=True).stdout.split('\n')
    v=[l.split(',') for l in o if ',' in l and 'overlap' not in l and 'look' not in l];return (0,1) if not v or v[0][2]=='burst' else (sum(float(a[3]) for a in v)/len(v),sum(float(a[4]) for a in v)/len(v))
C=[cfg() for _ in range(n)]
with ThreadPoolExecutor(os.cpu_count()) as e:
    A=list(e.map(lambda x:run(x,T[0],1),C));best=sorted(range(n),key=lambda i:-A[i][0])[:keep];print('1차 >=.7 인 수',sum(a[0]>=.7 for a in A),'폭주',sum(a==(0,1) for a in A),flush=True)
    F={(i,t):[e.submit(run,C[i],t,s) for s in (2,3,4,5)] for i in best for t in T};O=[]
    for i in best:
        r=[sum(f.result()[0] for f in F[i,t])/4 for t in T];z=[sum(f.result()[1] for f in F[i,t])/4 for t in T];O.append((r[0],i,r,z))
    for _,i,r,z in sorted(O,reverse=True):print(' '.join(f'{100*a:.0f}({100*b:.0f})' for a,b in zip(r,z)),'|',C[i],flush=True)
