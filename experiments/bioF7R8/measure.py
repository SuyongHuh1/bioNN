import csv,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
J=json.load(open('arms.json'));A=J['arms'];s0,n=J['seeds']
def go(j):
    a,k,s=j;big=k in J['big'];x=(f"SZ 96 SC .25 {J['big'][k]}" if big else f"NA {k} NB 2 SZ 96 NE {(k+4)*96} SC .25")
    o=subprocess.run([sys.argv[1],str(s)]+(J['q2']+' '+x+' '+A[a]).split(),capture_output=True,text=True,check=True).stdout.splitlines();q=[l.split(',') for l in o]
    if q[-1][2]=='99999':return [[a,k,s,t,v,0,1] for t,v in ([('seen',0)]+([('new',0)] if k=='xor' else []) if big else [('pair',50)])]
    return [[a,k,s,r[3],100*float(r[4]),100*float(r[5]),0] for r in q if r[1]=='all' and int(r[2])==200]
jobs=[(a,k,s) for s in range(s0,s0+n) for a in A for k in J['sizes'][a]]+[('new',k,s) for k in J['big'] for s in range(J['big_seeds'][0],sum(J['big_seeds']))]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,jobs))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('arm world seed task right silent dead'.split());c.writerows(r for z in Z for r in z)
