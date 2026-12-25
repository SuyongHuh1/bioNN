import subprocess,sys,json,csv,os
from concurrent.futures import ThreadPoolExecutor
exe=sys.argv[1];J=json.load(open('arms.json'));a,b=J['seeds']
C='steps own other inside unique share near_links long_links gate spread'.split()
def f(j):
    t,m,s=j;o=subprocess.run(f"{exe} {s} {J['base']} {J['tasks'][t]} {J['arms'][m]}",shell=True,capture_output=True,text=True,check=True).stdout;d={}
    for l in o.splitlines():
        p=l.split(',')
        if p[:2]==['R','all']:d['steps']=p[3]
        if p[0]=='C':d.update(own=p[1],other=p[2],inside=p[3],unique=p[4],share=p[5],near_links=p[6],long_links=p[7],gate=p[9])
        if p[0]=='D':d['spread']=p[1]
    if t=='n16':d.pop('share');d.pop('other');d.pop('spread')
    return [t,m,s]+[d.get(c,'') for c in C]
with ThreadPoolExecutor(os.cpu_count()) as e,open('cases.csv','w',newline='') as h:
    w=csv.writer(h,lineterminator='\n');w.writerow(['task','arm','seed']+C)
    for r in e.map(f,[(t,m,s) for t in J['tasks'] for m in J['arms'] for s in range(a,b+1)]):w.writerow(r);h.flush()
