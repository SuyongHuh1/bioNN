import csv,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));A=K['arms'];W=K['worlds']
def go(j):
    a,s,w=j;o=subprocess.run([sys.argv[1],str(s),'WD']+(W[w]+' '+K['all']+' '+A[a]).split(),capture_output=True,text=True,check=True)
    r=[l.split(',') for l in o.stdout.splitlines()];m=max(int(q[2]) for q in r);e=o.stderr.strip().split('\n');h=e[-2].split(',')[1:]+e[-1].split(',') if len(e)>1 and e[-2][0]=='P' else ['']*11
    return [[a,w]+q+h for q in r if int(q[2])==m]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,[(a,s,w) for s in range(204000,204012) for a in A for w in W if w!='chain' or a in K['chain_arms']]))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('arm world seed when limit task right silent shift rate purity time time_sd to_right to_other active pair covered single combos threshold'.split());c.writerows(r for z in Z for r in z)
