import json,subprocess,sys,csv
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));exe=sys.argv[1];S=range(int(sys.argv[2]),int(sys.argv[3])+1) if len(sys.argv)>3 else range(K['seeds'][0],K['seeds'][1]+1);out=sys.argv[4] if len(sys.argv)>4 else 'cases.csv'
def go(j):
    s,w,a=j;o=subprocess.run(f"ulimit -s 65536; {exe} {s} {K['base']} {K['world'][w]} {K['arms'][a]}",shell=True,executable='/bin/bash',capture_output=True,text=True,check=True).stdout;T={};R=[]
    for q in (l.split(',') for l in o.splitlines()):
        if q[0]=='T':T[tuple(q[1:5])]=q[5:9]
        if q[0]=='U':R.append([w,a,*q[1:6],q[7],q[8],q[10],q[11],*T.get(tuple(q[1:5]),['']*4)])
    return R
with ThreadPoolExecutor(2) as e:Z=list(e.map(go,[(s,w,a) for s in S for w in K['world'] for a in K['arms']]))
with open(out,'w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('world arm seed wiring task limit seen_whole seen_lines new_whole new_lines edits tags same_pairs same_right split_right'.split());c.writerows(r for z in Z for r in z)
