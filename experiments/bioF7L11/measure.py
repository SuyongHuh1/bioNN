import json,subprocess,sys,csv
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));exe=sys.argv[1];a,b=map(int,sys.argv[2:4]) if len(sys.argv)>3 else K['seeds'];out=sys.argv[4] if len(sys.argv)>4 else 'recall.csv'
def f(j):
    o=subprocess.run(f"{exe} {j[1]} {K['base']} {K['tasks'][j[0]]}",shell=True,capture_output=True,text=True,check=True,timeout=600).stdout
    L={tuple(l.split(',')[1:3]):l.split(',')[3:] for l in o.splitlines() if l[0]=='L'};return [[*j[0].split('/'),j[1],*l.split(',')[1:],*L.get(tuple(l.split(',')[1:3]),['',''])] for l in o.splitlines() if l[0]=='R']
with ThreadPoolExecutor(2) as e:R=[x for y in e.map(f,[(t,s) for s in range(a,b+1) for t in K['tasks']]) for x in y]
with open(out,'w',newline='') as g:
    w=csv.writer(g,lineterminator='\n');w.writerow('length reading seed rule gen steps full ends near corr speed extra exact'.split());w.writerows(R)
