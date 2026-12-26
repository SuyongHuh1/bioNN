import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));B=sys.argv[1]
def go(j):
    a,s=j;o,sz,sw=K['arms'][a];p=subprocess.run([B,str(s),'BIG','4','OUT',str(o),'SZ',str(sz),'NE',str((12+o)*sz+100)]+K['base'].split()+sw.split(),capture_output=True,text=True,check=True)
    y=[l.split()[1:] for l in p.stderr.splitlines() if l[:4]=='YSEL'];y=y[-1] if y else ['0']*7
    return [[a,s,r[3],r[2],r[4],r[5]]+y for r in (l.split(',') for l in p.stdout.splitlines())]
with ThreadPoolExecutor(2) as e,open('cases.csv','w') as f:
    f.write('arm,seed,part,limit,acc,silent,cells,own,other,own_total,rect_share,rect_fill,rect_random\n')
    for R in e.map(go,[(a,s) for a in K['arms'] for s in range(K['seeds'][0],K['seeds'][1]+1)]):
        for r in R:f.write(','.join(map(str,r))+'\n')
