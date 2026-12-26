import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
# python3 measure.py main|battery 저장할파일
K=json.load(open('arms.json'));R=open('r10.txt').read().split()+['DLY','0'];C=K['circuits'];S=range(K['seeds'][0],K['seeds'][1]+1);m=sys.argv[1]=='main'
J=[('./run',s,c,str(g)) for s in S for c in C for g in K['gaps']] if m else [('./battery',s,c,t) for s in S for c in K['battery']['circuits'] for t in K['battery']['tasks']]
def go(j):
    b,s,c,t=j;o=subprocess.run([b,str(s),t]+R+C[c].split(),capture_output=True,text=True).stdout
    return ''.join(f'{c},{t},{s},'+','.join(l.split(',')[1 if m else 2:])+'\n' for l in o.splitlines())
with ThreadPoolExecutor(os.cpu_count()) as e:
    with open(sys.argv[2],'w') as f:
        f.write('circuit,task,seed,part,correct,silent,burst\n')
        for z in e.map(go,J):f.write(z);f.flush()
