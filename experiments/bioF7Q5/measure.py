import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'))
def go(j):
    a,s=j;o=subprocess.run([sys.argv[1],str(s)]+K['arms'][a].split(),capture_output=True,text=True,check=True);r={l.split(',')[3]:l.split(',') for l in o.stdout.splitlines()};L=[l.split() for l in o.stderr.splitlines() if l.startswith('LINK')]
    if 'new' not in r:return [a,s,1]+[0]*7
    return [a,s,0,r['seen'][4],r['seen'][5],r['new'][4],r['new'][5],L[0][2],L[0][3],L[0][8]]
with ThreadPoolExecutor(2) as e,open('cases.csv','w') as f:
    f.write('arm,seed,dead,seen,seen_silent,new,new_silent,link_same,link_other,outcome_to_A\n')
    for r in e.map(go,[(a,s) for a in K['arms'] for s in range(K['seeds'][0],K['seeds'][1]+1)]):f.write(','.join(map(str,r))+'\n')
