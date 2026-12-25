import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
# python3 measure.py 실행파일 [저장할 파일]
K=json.load(open('arms.json'));S=K['seeds']
def go(j):
    s,c,w=j;r=subprocess.run([sys.argv[1],str(s)]+f"{K['worlds'][w]} W0 .5 {K['circuits'][c]} CAP 256 DIAG 2".split(),capture_output=True,text=True,check=True)
    c='nw_give' if c=='no_wait' else c;z=[f'{c},{w},'+','.join(l.split(',')[:7])+','+l.split(',')[7]+','+l.split(',')[-1] for l in r.stdout.splitlines() if l.split(',')[3] in('64','256')]
    return z+[f'{c},{w},'+','.join(l.split(',')[:3])+',256,speak,'+f'{int(l.split(",")[5])/int(l.split(",")[3]):.4f},{int(l.split(",")[6])/int(l.split(",")[5]):.4f},0,0' for l in r.stderr.splitlines() if len(l.split(','))==7]
J=[(s,c,w) for s in range(S[0],S[1]+1) for c in K['circuits'] for w in(K['worlds'] if c=='give' else K['ablation_worlds'])]
with ThreadPoolExecutor(os.cpu_count()) as e:R=list(e.map(go,J))
with open(sys.argv[2] if len(sys.argv)>2 else 'cases.csv','w') as f:f.write('circuit,world,seed,wiring,task,limit,part,a,b,cells,links\n'+''.join(l+'\n' for z in R for l in z))
