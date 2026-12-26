import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
# python3 measure.py main|battery 저장할파일
K=json.load(open('arms.json'));R=open('r10.txt').read().split()+['DLY','0'];C=K['circuits'];s0,s1=K['seeds']
if sys.argv[1]=='main':
    J=[('./run',s,c,str(g),x) for s in range(s0,s1+1) for c,x in C.items() for g in K['gaps']]+[('./run',s,c,str(g),x) for s in range(s0,s1+1) for c,x in K['diagnosis']['circuits'].items() for g in K['diagnosis']['gaps']]
else:
    B=K['battery'];J=[('./battery',s,c,t,C[c]) for s in range(B['seeds'][0],B['seeds'][1]+1) for c in B['circuits'] for t in B['tasks']]
def go(j):
    b,s,c,t,x=j;o=subprocess.run([b,str(s),t]+R+x.split(),capture_output=True,text=True).stdout
    return ''.join(f'{c},{t},{s},'+','.join(l.split(',')[1 if b=='./run' else 2:])+'\n' for l in o.splitlines())
with ThreadPoolExecutor(os.cpu_count()) as e:
    with open(sys.argv[2],'w') as f:
        f.write('circuit,task,seed,part,correct,silent,burst\n')
        for z in e.map(go,J):f.write(z);f.flush()
