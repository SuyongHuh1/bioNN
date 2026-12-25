import csv,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));A=K['arms'];W=K['worlds']
def go(j):
    a,s,w=j;o=subprocess.run([sys.argv[1],str(s),'WD']+(W[w]+' '+A[a]).split(),capture_output=True,text=True,check=True).stdout.splitlines()
    r=[l.split(',') for l in o];m=max(int(q[2]) for q in r);return [[a,w]+q for q in r if int(q[2])==m]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,[(a,s,w) for a in A for w in W if a in('r2','slow_loss') or w in K['few'] for s in range(202000,202012)]))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('arm world seed when limit task right silent shift rate'.split());c.writerows(r for z in Z for r in z)
