import json,subprocess,sys,csv,os
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
# python3 measure.py ./run [첫 시드 끝 시드 출력]. 시드마다 배선 둘, 과제 둘의 평균. 다 맞혀 멈춘 회로는 100으로 남긴다
K=json.load(open('arms.json'));exe=sys.argv[1];a,b=map(int,sys.argv[2:4]) if len(sys.argv)>3 else K['seeds'];out=sys.argv[4] if len(sys.argv)>4 else 'cases.csv'
def f(j):
    g,m,s=j;o=subprocess.run(f"ulimit -s 65536; {exe} {s} {K['base']} {K['gaps'][g]} {K['arms'][g][m]}",shell=True,executable='/bin/bash',capture_output=True,text=True,check=True).stdout;H=defaultdict(dict);W=defaultdict(int);P=defaultdict(dict)
    for q in (l.split(',') for l in o.splitlines()):
        if q[0]=='L':H[q[2],q[3]][int(q[4])]=100*int(q[5])/int(q[6]);W[q[2],q[3]]=int(q[7])
        if q[0]=='P':P[q[2],q[3]][int(q[4])]=100*float(q[5])
    r=[sum(h.get(l,100 if max(h.values())==100 else None) for h in H.values())/len(H) for l in (1024,4096)]
    l=[f'{sum(p[4096] for p in P.values())/len(P):.4g}'] if P else []
    return [g,m,s,len(H)]+[f'{x:.4g}' for x in r]+[sum(max(h.values())==100 for h in H.values()),f'{sum(W.values())/len(W):.4g}']+l
J=[(g,m,s) for s in range(a,b+1) for g in K['gaps'] for m in K['arms'][g]]
with ThreadPoolExecutor(os.cpu_count()) as e,open(out,'w',newline='') as h:
    w=csv.writer(h,lineterminator='\n');n=0
    for r in e.map(f,J):
        if not n:w.writerow('gap arm seed circuits acc1024 acc4096 perfect edits'.split()+(['lines'] if len(r)>8 else []))
        n+=1;w.writerow(r);h.flush()
