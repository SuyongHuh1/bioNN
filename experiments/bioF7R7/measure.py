import csv,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
J=json.load(open('arms.json'));k=J['k']
def go(j):
    a,A,s=j;o=subprocess.run([sys.argv[1],str(s)]+(J['base']+f" NA {A} NB 2 SZ {24*k} NE {(A+4)*24*k} SC {1/k} "+J['arms'][a]).split(),capture_output=True,text=True,check=True,env={**os.environ,'DIAG':'1'})
    q=o.stdout.splitlines()[-1].split(',')
    if q[2]=='99999':return [a,A,s,50,0,'','','','',1]
    e={l.split()[0]:l.split()[1:] for l in o.stderr.splitlines()};f=lambda x:round(100*float(x),2);return [a,A,s,f(q[4]),f(q[5]),f(e['IN'][0]),f(e['LIN'][0]),f(e['LIN'][2]),e['LIN'][3],0]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,[(a,A,s) for a in J['arms'] for A in J['sizes'] for s in range(J['seeds'][0],J['seeds'][1]+1)]))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('arm A seed right silent decode ideal_sum learned_sum ratio dead'.split());c.writerows(Z)
