import json,subprocess,sys,csv
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));exe=sys.argv[1];S=range(int(sys.argv[2]),int(sys.argv[3])+1) if len(sys.argv)>3 else range(K['seeds'][0],K['seeds'][1]+1);out=sys.argv[4] if len(sys.argv)>4 else 'cases.csv'
def go(j):
    s,w,a=j;o=subprocess.run(f"ulimit -s 65536; {exe} {s} {K['base']} {K['arms'][w][a]}",shell=True,executable='/bin/bash',capture_output=True,text=True,check=True).stdout
    return [[w,a,*q[1:11],*q[12:15]] for q in (l.split(',') for l in o.splitlines()) if q[0]=='U']
with ThreadPoolExecutor(2) as e:Z=list(e.map(go,[(s,w,a) for s in S for w in K['arms'] for a in K['arms'][w]]))
with open(out,'w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('world arm seed wiring task limit seen_whole seen_up seen_low new_whole new_up new_low same_pairs same_right steady'.split());c.writerows(r for z in Z for r in z)
