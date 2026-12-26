import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));R=open('r10.txt').read().split()+'DLY 0 AGE .5 SC 8'.split();S=range(K['seeds'][0],K['seeds'][1]+1)
J=[(b,s,c,t) for s in S for c in K['circuits'] for b,ts in(('./battery',K['tasks']),('./run',map(str,K['gaps']))) for t in list(ts)]
def go(j):
    b,s,c,t=j;x=K['circuits'][c].split()
    o=subprocess.run([b,str(s),t]+R+x,capture_output=True,text=True).stdout;m=b=='./run'
    return ''.join(f'{c},{"g" if m else ""}{t},{s},'+','.join(l.split(',')[1 if m else 2:])+'\n' for l in o.splitlines())
with ThreadPoolExecutor(os.cpu_count()) as e,open('cases.csv','w') as f:
    f.write('circuit,task,seed,part,correct,silent,burst\n')
    for z in e.map(go,J):f.write(z);f.flush()
