import json,subprocess,sys,csv
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));exe=sys.argv[1];a,b=map(int,sys.argv[2:4]) if len(sys.argv)>3 else K['seeds'];out=sys.argv[4] if len(sys.argv)>4 else 'cases.csv'
def f(j):
    o=subprocess.run(f"ulimit -s 65536; {exe} {j[1]} {K['base']} {K['arms'][j[0]]}",shell=True,executable='/bin/bash',capture_output=True,text=True,check=True).stdout
    return [[*j[0].split('/'),*q[1:9]] for q in (l.split(',') for l in o.splitlines()) if q[0]=='L']
with ThreadPoolExecutor(2) as e:R=[x for y in e.map(f,[(t,s) for s in range(a,b+1) for t in K['arms']]) for x in y]
with open(out,'w',newline='') as g:
    w=csv.writer(g,lineterminator='\n');w.writerow('depth arm seed wiring task limit right of edits errors'.split());w.writerows(R)
