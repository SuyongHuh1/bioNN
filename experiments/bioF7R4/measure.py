import csv,json,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));A=K['arms'];W=K['worlds']
def go(j):
    a,s,w=j;o=subprocess.run([sys.argv[1],str(s),'WD']+(W[w]+' '+K['all']+' '+A[a]).split(),capture_output=True,text=True,check=True)
    r=[l.split(',') for l in o.stdout.splitlines()];m=max(int(q[2]) for q in r);h=re.search(r'켜지는 세포 (\d+), 조합 ([\d.]+)',o.stderr);return [[a,w]+q+(list(h.groups()) if h else ['','']) for q in r if int(q[2])==m]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,[(a,s,w) for s in range(203000,203012) for a in A for w in W if w not in K['few'] or a in K['few_arms']]))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('arm world seed when limit task right silent shift rate free_cells free_combos'.split());c.writerows(r for z in Z for r in z)
