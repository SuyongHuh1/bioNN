import json,subprocess,sys,csv,os
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
K=json.load(open('arms.json'));exe=sys.argv[1];a,b=map(int,sys.argv[2:4]) if len(sys.argv)>3 else K['seeds'];out=sys.argv[4] if len(sys.argv)>4 else 'cases.csv'
# 시드마다 배선 둘, 과제 둘의 평균 정확도. 다 맞혀 멈춘 회로는 100으로 남긴다
def f(j):
    m,s=j;o=subprocess.run(f"ulimit -s 65536; {exe} {s} {K['base']} {K['arms'][m]}",shell=True,executable='/bin/bash',capture_output=True,text=True,check=True).stdout;H=defaultdict(dict)
    for q in (l.split(',') for l in o.splitlines()):
        if q[0]=='L':H[q[2],q[3]][int(q[4])]=100*int(q[5])/int(q[6])
    top=16384 if '16384' in K['arms'][m] else 4096;r=[]
    for l in (1024,4096,16384):r.append('' if l>top else '%.4g'%(sum(h.get(l,100) for h in H.values())/len(H)))
    return [m,s,len(H)]+r+[sum(max(h.values())==100 for h in H.values())]
with ThreadPoolExecutor(os.cpu_count()) as e:R=list(e.map(f,[(m,s) for s in range(a,b+1) for m in K['arms']]))
R.sort(key=lambda r:(list(K['arms']).index(r[0]),r[1]))
with open(out,'w',newline='') as h:w=csv.writer(h,lineterminator='\n');w.writerow('arm seed circuits acc1024 acc4096 acc16384 perfect'.split());w.writerows(R)
