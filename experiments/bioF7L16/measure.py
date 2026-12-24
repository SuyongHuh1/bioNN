import json,subprocess,sys,csv,os
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
K=json.load(open('arms.json'));exe=sys.argv[1];a,b=map(int,sys.argv[2:4]) if len(sys.argv)>3 else K['seeds'];out=sys.argv[4] if len(sys.argv)>4 else 'cases.csv'
# 시드마다 배선 둘, 과제 둘의 평균 정확도. 다 맞혀 멈춘 회로는 100으로 남긴다
def f(j):
    g,m,s=j;o=subprocess.run(f"ulimit -s 65536; {exe} {s} {K['base']} {K['gaps'][g]} {K['arms'][m]}",shell=True,executable='/bin/bash',capture_output=True,text=True,check=True).stdout;H=defaultdict(dict)
    for q in (l.split(',') for l in o.splitlines()):
        if q[0]=='L':H[q[2],q[3]][int(q[4])]=100*int(q[5])/int(q[6])
    r=[]
    for l in (1024,4096):r.append(sum(h.get(l,100 if max(h.values())==100 else None) for h in H.values())/len(H))
    return [g,m,s,len(H)]+[f'{x:.4g}' for x in r]+[sum(max(h.values())==100 for h in H.values())]
with ThreadPoolExecutor(os.cpu_count()) as e:R=list(e.map(f,[(g,m,s) for g in K['gaps'] for m in K['arms'] for s in range(a,b+1)]))
with open(out,'w',newline='') as h:w=csv.writer(h,lineterminator='\n');w.writerow('gap arm seed circuits acc1024 acc4096 perfect'.split());w.writerows(R)
