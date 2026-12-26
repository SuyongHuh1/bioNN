# python3 measure.py ./run ./split
import csv,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
J=json.load(open('arms.json'));r1=range(J['seeds1'][0],J['seeds1'][1]+1);r2=range(J['seeds2'][0],J['seeds2'][1]+1)
def one(j):
    a,s=j;x=J['part1'][a].replace('self',J['self']);o=subprocess.run([sys.argv[1],str(s)]+(J['mem']+' '+x).split(),capture_output=True,text=True,check=True)
    v={l.split(',')[1]:float(l.split(',')[4])*100 for l in o.stdout.splitlines() if l.split(',')[3]=='seen'};e=o.stderr.strip().split('\n');p=float(e[-2].split(',')[1]) if len(e)>1 and e[-2][:1]=='P' else 0;n=e[-1].split(',')
    return [a,s,round(v.get('all',0),3),round(v.get('free_off',0),3),p,n[1] if len(n)>2 else 0,n[2] if len(n)>2 else 0,'']
def two(j):
    a,s=j;A,k,x=J['part2'][a];c=f"NA {A} NB 2 SZ {24*k} NE {(A+4)*24*k} SC {1/k} ";o=subprocess.run([sys.argv[2],str(s)]+(J['q2']+' '+c+x.replace('cap',J['cap'])).split(),capture_output=True,text=True,check=True,env={**os.environ,'DIAG':'1'})
    q=o.stdout.splitlines()[-1].split(',');d=[l for l in o.stderr.splitlines() if l[:3]=='SEL'];dead=q[2]=='99999';return [a,s,50 if dead else round(100*float(q[4]),3),'','','','',round(100*float(q[5]),3)]+[round(100*float(d[0].split()[2]),1) if d else '',int(dead)]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=[r+['',''] for r in e.map(one,[(a,s) for a in J['part1'] for s in r1])]+list(e.map(two,[(a,s) for a in J['part2'] for s in r2]))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('arm seed right free_off purity pair covered silent split dead'.split());c.writerows(Z)
