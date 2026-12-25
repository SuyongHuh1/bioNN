import csv,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
J=json.load(open('arms.json'));B=J['base'];S=range(J['seeds'][0],J['seeds'][1]+1)
M={a:((B+' ') if b else '')+x for a,(b,x) in J['main'].items()}
jobs=[(a,f'fork{k}',f'WD 7 FK {k} {x}',s) for a,x in M.items() for k in J['forks'] for s in S]
jobs+=[(a,'fork4',f'WD 7 FK 4 {B} {x}',s) for a,x in J['vary'].items() for s in S]
jobs+=[(a,f'old{w}',f'WD {w} {M[a]}',s) for a in J['old'] for w in(1,2) for s in S]
def go(j):
    a,w,x,s=j;o=subprocess.run([sys.argv[1],str(s)]+x.split(),capture_output=True,text=True,check=True).stdout.splitlines()
    q=[l.split(',') for l in o];q=[r for r in q if r[1]=='all' and r[2]!='0']
    end=max(int(r[2]) for r in q);q=[r for r in q if int(r[2])==end] # 중간(50번) 기록은 버리고 끝만
    return [[a,w,s,int(r[2]=='99999'),r[3],r[4],r[6] if r[3]=='fork' else ''] for r in q]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,jobs))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('arm world seed dead task right links'.split());c.writerows(r for z in Z for r in z)
