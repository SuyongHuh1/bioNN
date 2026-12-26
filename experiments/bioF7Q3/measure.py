import json,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));B=sys.argv[1]
def go(j):
    a,s=j;na,nb,sz,sw=K['arms'][a];ne=(na+nb+2)*sz+100
    w=sw.replace('old',K['old']).replace('new',K['new'],1).split()
    c=[B,str(s),'WD','3','SZ',str(sz),'KN','1','NE',str(ne),'CAP','120']+(['NA',str(na),'NB',str(nb)] if 'BIG' not in sw else [])+w
    p=subprocess.run(c,capture_output=True,text=True,check=True,env={**os.environ,'DIAG':'1'});y=[l.split()[1:] for l in p.stderr.splitlines() if l.startswith('YSEL')];y=y[-1] if y else ['']*4
    o=[l.split(',') for l in p.stdout.splitlines()]
    if 'BIG' in sw:return [[a,s,r[3],r[2],r[4],r[5]]+['']*4 for r in o]
    return [[a,s,'seen',o[-1][2],o[-1][4],o[-1][5]]+y]
J=[(a,s) for a in K['arms'] for s in range(K['seeds'][0],K['seeds'][1]+1)]
with ThreadPoolExecutor(2) as e,open('cases.csv','w') as f:
    f.write('arm,seed,part,limit,acc,silent,outcome_cells,own_combos,other_combos,own_total\n')
    for R in e.map(go,J):
        for r in R:f.write(','.join(map(str,r))+'\n')
