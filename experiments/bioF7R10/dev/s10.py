import sys,random,subprocess
from concurrent.futures import ThreadPoolExecutor,as_completed
B="W0 0.03405 TX 3.333 TA 3.423 TB 6.256 PC 0.7865 GL 0 HR 0 SC .5 SZ 48 NEWR 1 VT 6 TH 1.327 "
EXE='/tmp/r9f'
def go(w,x,s):
    o=subprocess.run([EXE,str(s)]+(w+' '+B+x).split(),capture_output=True,text=True).stdout.splitlines();L=[l.split(',') for l in o]
    if any(l[2]=='99999' for l in L):return None
    L=[l for l in L if l[1]=='all' and l[2]=='200'];return [round(100*float(l[4])) for l in L]
CH='WD 2 NE 1104';X=lambda A:f'WD 3 NA {A} NB 2 NE {(A+4)*48}'
def one(x,n=3,cut=(35,66)):
    v=[]
    for s in range(1,n+1):
        c=go(CH,x,s);c=sum(c[3:])/3 if c else -1
        if s==1 and c<cut[0]:return x,[(round(c),None,None)]
        a=go(X(8),x,s);a=a[-1] if a else -1
        if s==1 and a<cut[1]:return x,[(round(c),a,None)]
        b=go(X(2),x,s);v.append((round(c),a,b[-1] if b else -1))
    return x,v
def run(L,n=3,cut=(35,66)):
    with ThreadPoolExecutor(2) as e:
        for q in as_completed([e.submit(one,x,n,cut) for x in L]):
            x,v=q.result();k=len(v) if v[0][2] is not None else 0;m=[round(sum(t[i] for t in v)/len(v)) for i in(0,1,2)] if k else list(v[0]);sc=min(m[0]-70,m[1]-80,m[2]-75) if k else -99;print(k,sc,m,v,'|',x,flush=True)
if __name__=='__main__':
    random.seed(int(sys.argv[1]));C=random.choice
    run([f"DM {C([15,20,25,30])} EP {C([.5,.55,.6,.65,.7])} GE {C([4,6,8,10])} GI {C([.35,.5,1,2])} ES {C([.35,.4,.45,.5])} ETA {C([.05,.1,.15,.25])} DP {C([.03,.06,.1,.15])} FA {C([.05,.15,.3])} TF {C([100,400])} NOI .02" for _ in range(int(sys.argv[2]))])
