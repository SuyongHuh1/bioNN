import subprocess,sys,json,csv,os
from concurrent.futures import ThreadPoolExecutor
exe=sys.argv[1];J=json.load(open('arms.json'));a,b=J['seeds']
C='steps near own partner own_cleared partner_cleared split one stable cells links'.split()
def f(j):
    t,m,s=j;o=subprocess.run(f"{exe} {s} {J['base']} {J['tasks'][t]} {J['arms'][m]}",shell=True,capture_output=True,text=True,check=True).stdout;d={}
    for l in o.splitlines():
        p=l.split(',')
        if p[:2]==['R','all']:d.update(steps=p[3],near=p[6])
        if p[:2]==['B','asis']:d.update(own=p[2],partner=p[3],split=p[4],one=p[5])
        if p[:2]==['B','zap']:d.update(own_cleared=p[2],partner_cleared=p[3])
        if p[0]=='G':d.update(stable=p[1],cells=p[6],links=p[8])
    if t in('8','24'):
        for k in('own','partner','split'):d.pop(k,0)
    return [t,m,s]+[d.get(c,'') for c in C]
with ThreadPoolExecutor(os.cpu_count()) as e,open('recall.csv','w',newline='') as h:
    w=csv.writer(h,lineterminator='\n');w.writerow(['task','arm','seed']+C)
    for r in e.map(f,[(t,m,s) for t in J['tasks'] for m in J['arms'] for s in range(a,b+1)]):w.writerow(r)
