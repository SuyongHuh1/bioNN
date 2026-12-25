import csv,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
A=json.load(open('arms.json'))
def go(j):
    a,s,w=j;o=subprocess.run([sys.argv[1],str(s),'WD',w]+A[a].split(),capture_output=True,text=True,check=True).stdout.splitlines()
    r=[l.split(',') for l in o];m=max(int(q[2]) for q in r);return [[a]+q for q in r if int(q[2]) in(0,m)]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,[(a,s,w) for a in A for s in range(201000,201012) for w in '12']))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('arm seed pace limit task right silent shift rate'.split());c.writerows(r for z in Z for r in z)
