import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
# python3 measure.py 실행파일 [저장할 파일]
K=json.load(open('arms.json'));R=open('r10.txt').read().split()+['DLY','0'];S=range(K['seeds'][0],K['seeds'][1]+1)
J=[(s,c,t,(x+' '+' '.join(v.split()[1:])).split(),v.split()[0]) for s in S for c,x in K['circuits'].items() for t,v in K['tasks'].items()]+[(s,c,t,x.split(),t) for s in S for c,(x,ts) in K['extra'].items() for t in ts]
def go(j):
    s,c,t,x,w=j;o=subprocess.run([sys.argv[1],str(s),w]+R+x,capture_output=True,text=True).stdout
    return ''.join(f'{c},{t},{s},'+','.join(l.split(',')[2:])+'\n' for l in o.splitlines())
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,J))
open(sys.argv[2] if len(sys.argv)>2 else 'cases.csv','w').write('circuit,task,seed,part,correct,silent,burst\n'+''.join(Z))
