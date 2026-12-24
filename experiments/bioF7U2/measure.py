import json,subprocess,sys,csv
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));exe=sys.argv[1];what=sys.argv[2] if len(sys.argv)>2 else 'both';pre=sys.argv[5] if len(sys.argv)>5 else ''
def run(seed,x):return [l.split(',') for l in subprocess.run(f"ulimit -s 65536; {exe} {seed} {K['base']} {x}",shell=True,executable='/bin/bash',capture_output=True,text=True,check=True).stdout.splitlines()]
def rng(k):return range(int(sys.argv[3]),int(sys.argv[4])+1) if len(sys.argv)>4 else range(K[k][0],K[k][1]+1)
def learn(j):
    Q=run(j[0],K['depth'][j[1]]+' '+K['arms'][j[2]]);P={tuple(q[1:5]):q[5:7] for q in Q if q[0]=='P'}
    return [[j[1],j[2],*q[1:9],*P[tuple(q[1:5])]] for q in Q if q[0]=='L']
def probe(j):
    S=defaultdict(list)
    for q in run(j[0],K['depth'][j[1]]+' '+K['probe']):
        if q[0]=='Q' and int(q[6]) in (0,1,3,6):own,net=float(q[8]),float(q[8])+float(q[9]);S[q[4],int(q[6])].append((own<-.02,net<-.2,net>.2,int(q[11]),own,net))
    return [[j[1],j[0],l,{0:'signal',1:'flipped',3:'random',6:'quiet'}[p],len(v),*[f'{sum(x[i] for x in v)/len(v):.4f}' for i in range(6)]] for (l,p),v in S.items()]
def go(f,J,out,head):
    with ThreadPoolExecutor(2) as e:R=[x for y in e.map(f,J) for x in y]
    with open(pre+out,'w',newline='') as g:w=csv.writer(g,lineterminator='\n');w.writerow(head.split());w.writerows(R)
if what in('both','probe'):go(probe,[(s,d) for s in rng('probe_seeds') for d in K['depth']],'probe.csv','depth seed limit pick n own_better all_better all_worse touched own net')
if what in('both','learn'):go(learn,[(s,d,a) for s in rng('seeds') for d in K['depth'] for a in K['arms']],'cases.csv','depth arm seed wiring task limit whole of edits errors lines scene')
